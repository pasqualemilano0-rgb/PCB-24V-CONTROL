"""Simulatore offline di un canale, potenza in mW ed energia in mJ."""
from pathlib import Path
from itertools import product
import sys,csv,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.21'))
from alimentazione import valuta
from bilancio import calcola,Caso

def pausa(stress,eta):
    a=5.25 if stress else 5
    p33,_,precedente=valuta(stress,eta)
    r=47*(.99 if stress else 1)
    return precedente-2*a*a*(1/10-1/r)-a*(.080-.002)

def reset(v,r,ua,pf):
    alto=v-r*ua/1000
    if alto<=.7*v:
        return None
    return r*pf/1000*math.log(alto/(alto-.7*v))

def verifica_ciclo(stress,eta,v,i,on,uf):
    p=pausa(stress,eta)
    # La V0.20 conteggia il driver senza le perdite del convertitore.
    driver=3.465*(3.465-1.3)/(.180*.99)+2*3.465**2/(48*.99)
    base=60+driver*(1/eta-1)
    # Riserva prudenziale di potenza per conversione anche fuori dall'impulso.
    c=Caso(v,i,on,1000-on,uf,base,pausa=p)
    r=calcola(c)
    if r['esito']=='POTENZA':
        return p,r,None
    ingresso=(v-2)*(i-.5-v*(2/210+1/47)/.99)*.85
    ripresa=10.1*(v-2)/(i-.5-v*(2/210+1/47)/.99)+15
    energia=(14.7*5.25**2+44*3.465**2/eta)/2000
    pronta=ripresa+1000*(1+energia)/(ingresso-base)+28
    carica=max(0,on-pronta)*max(0,(ingresso-base)*.85-1)/1000
    margine=min(uf*.7*144/2000,carica)-uf*.7*36/2000-r['ponte_mJ']
    if margine<=0 and r['esito']=='CANDIDATO':
        r['esito']='AVVIO'
    return p,r,margine

def scrivi(out):
    with open(out/'cicli.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['profilo','eta','V','mA','on_ms','off_ms','uF','pausa_mW','margine_avvio_mJ','saldo_mJ','esito'])
        for s,e,v,i,on,u in product((False,True),(.8,.84,.9),(18,24,28,32),(5,10,20),(250,500,750),(470,680,750,820,1000,1500)):
            p,r,m=verifica_ciclo(s,e,v,i,on,u)
            w.writerow(['stress' if s else 'centrale',e,v,i,on,1000-on,u,round(p,4),
                        '' if m is None else round(m,4),r['saldo_mJ'],r['esito']])
    with open(out/'reset.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['V','kOhm','dispersione_uA','pF','salita_us'])
        for t in product((4.75,5.25),(46.53,47.47),(1,5,10,20,30,35),(5,20,100,200)):
            us=reset(*t)
            w.writerow([*t,'SOGLIA_NON_RAGGIUNTA' if us is None else round(us,4)])

if __name__=='__main__': scrivi(Path(sys.argv[1]))
