"""Bilancio energetico per un canale, senza comandi. mW, mJ, ms, µF."""
from dataclasses import dataclass
from itertools import product
from math import isfinite
from pathlib import Path
import csv,sys

@dataclass(frozen=True)
class Caso:
    v:int=24
    ma:int=10
    on:int=500
    off:int=500
    uf:int=1000
    base:int=60
    alto:float=12
    basso:float=6
    utile:float=.7
    carica:float=.85
    scarica:float=.8
    perdita:float=1
    cicli:int=90
    pausa:int=30

def calcola(c,interruzione=None):
    if (any(type(x) not in (float,int) or not isfinite(x) or x<=0 for x in vars(c).values())
        or type(c.cicli)!=int or c.cicli<2 or not c.v-2>c.alto>c.basso
        or max(c.utile,c.carica,c.scarica)>1 or c.base<9 or not 9<=c.pausa<=c.base):
        raise ValueError('parametri')
    i=c.ma-.5-c.v*(2/210+1/47)/.99
    potenza=(c.v-2)*i*.85
    extra=3.465*(3.465-1.3)/(.180*.99)+2*3.465**2/(48*.99)
    dati=dict(V=c.v,mA=c.ma,on_ms=c.on,off_ms=c.off,base_mW=c.base,pausa_mW=c.pausa,
              alto_V=c.alto,basso_V=c.basso,uF=c.uf)
    if potenza<=c.base+extra:
        return dict(**dati,primo_ms='',utile_mJ='',ponte_mJ='',saldo_mJ='',
                    min_uF='',continuita=0,esito='POTENZA')
    ripresa=10.1*(c.v-2)/i+15
    freddo=ripresa+1000/(potenza-c.base)+28
    # Caso di risposta 10 ms. REQ da +15 fino a +55 ms, rilascio confermato a +69.
    primo=ripresa+15+19
    k=c.utile/2000
    massimo=c.uf*k*c.alto**2
    minimo=c.uf*k*c.basso**2
    ponte=((c.off+ripresa)*(c.pausa/c.scarica+c.perdita)/1000+.03/c.scarica)
    limite=ponte/(k*(c.alto**2-c.basso**2))
    def raccolta(ms,driver):
        return max(0,ms)*max(0,(potenza-c.base)*c.carica-c.perdita)/1000-driver*extra*c.carica/1000
    saldo=raccolta(c.on-ripresa,40)-ponte
    energia=0
    caldo=False
    n=0
    persa=False
    for ciclo in range(c.cicli):
        if caldo:
            n+=1
        ingresso=ripresa if caldo else freddo
        if c.on<=ingresso or (caldo and c.on<ripresa+69):
            break
        if caldo:
            for ms,driver in ((15,0),(40,40),(c.on-ingresso-55,0)):
                energia=min(massimo,energia+raccolta(ms,driver))
        else:
            energia=min(massimo,raccolta(c.on-ingresso,0))
        persa=ciclo==interruzione
        caldo=(energia>minimo+ponte and c.off>=250 and not persa)
        if not caldo:
            break
        energia-=ponte
    if persa: esito="PERDITA"
    elif c.on<ripresa+69 or c.off<250: esito='FINESTRA'
    elif massimo-minimo<=ponte: esito='CAPACITA'
    elif n==0: esito='PRIMA_CARICA'
    elif saldo<=0 or n<c.cicli-1 or not caldo: esito='RICARICA'
    elif primo>=100: esito='TEMPO'
    else: esito='CANDIDATO'
    return dict(**dati,primo_ms=round(primo,3),utile_mJ=round(massimo-minimo,4),
            ponte_mJ=round(ponte,4),saldo_mJ=round(saldo,4),min_uF=round(limite,2),
            continuita=n,esito=esito)

def griglia():
    for v,i,(on,off),(p,idle),(hi,lo),u in product((18,24,28,32),(5,10,20),
            ((250,750),(500,500),(750,250)),((60,30),(60,60),(90,90)),((3.3,2.2),(12,6)),
            (100,470,680,1000,1500,2200,3300,4700,10000,22000,47000)):
        yield calcola(Caso(v,i,on,off,u,p,hi,lo,pausa=idle))

if __name__=='__main__':
    rows=list(griglia())
    for nome,righe in [('matrice',rows),('sintesi',[])]:
        if nome=='sintesi':
            gruppi={}
            for r in rows:
                key=tuple(list(r.values())[:8])
                if key not in gruppi:
                    gruppi[key]=dict(list(r.items())[:8],min_uF=r['min_uF'],tagli_uF='')
                if r['esito']=='CANDIDATO':
                    gruppi[key]['tagli_uF']+=str(r['uF'])+' '
            righe=list(gruppi.values())
            for r in righe: r['tagli_uF']=r['tagli_uF'].strip() or 'nessuno'
        with open(Path(sys.argv[1])/(nome+'.csv'),'w') as f:
            w=csv.DictWriter(f,fieldnames=righe[0],lineterminator='\n')
            w.writeheader()
            w.writerows(righe)
