"""Bilancio limite, senza GPIO. Unità ms, mA, mW, µF, mJ."""
from pathlib import Path
import sys,csv,math
from itertools import product
from collections import Counter
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'V0.10'),str(root/'V0.12')]
from energia import Caso
from avvio import Consensi,Avvio,Memoria

def valuta(c,cin=10.1,reset=28,salva=.03):
    if any(type(x) not in (float,int) or not math.isfinite(x) or x<0
           for x in (*vars(c).values(),cin,reset,salva)):
        raise ValueError('dati')
    if not (c.volt>c.caduta_v and c.v_max>c.v_min>0 and c.on_ms>0
            and all(0<x<=1 for x in (c.frazione,c.eta,c.eta_carica))
            and type(c.cicli) is int and c.cicli>0):
        raise ValueError('campo')
    bus=c.volt-c.caduta_v
    ma=c.limite_ma-c.iq_ma
    netto=bus*ma*c.eta-c.attiva_mw
    base=dict(V=c.volt,mA=c.limite_ma,on_ms=c.on_ms,off_ms=c.off_ms,
              attiva_mW=c.attiva_mw,pausa_mW=c.pausa_mw)
    if netto<=0:
        return dict(**base,pronto_ms=None,margine_mJ=None,esito='POTENZA')
    boot=cin*bus/ma+c.avvio_ms+1000*c.boot_mj/netto
    s=Avvio(Memoria(0,'PULITO'))
    ok=Consensi(*([True]*8))
    test=next((t for t in range(0,101,5) if s.campione(t,1/3,1/3,True,ok)),None)
    pronto=None if test is None else boot+reset+test
    k=c.capacita_uf*c.frazione/2000
    e=0
    minimo=math.inf
    for _ in range(c.cicli):
        e=min(k*c.v_max**2,e+max(0,c.on_ms-boot)*netto*c.eta_carica/1000)
        e-=salva+c.pausa_mw*c.off_ms/1000
        minimo=min(minimo,e-k*c.v_min**2)
        if minimo<=0:
            break
    esito=('TEMPO' if pronto is None or pronto>=min(100,c.on_ms) else
           'RISERVA' if minimo<=0 else 'CANDIDATO')
    return dict(**base,pronto_ms=None if pronto is None else round(pronto,3),
                margine_mJ=round(minimo,6),esito=esito)

def matrice():
    for v,i,(on,off),p,load in product((18,24,28,32),(5,10,20),
            ((250,750),(500,500),(750,250)),(.1,.5,60,300),(60,30)):
        yield valuta(Caso(volt=v,limite_ma=i,on_ms=on,off_ms=off,pausa_mw=p,attiva_mw=load))

if __name__=='__main__':
    rows=list(matrice())
    out=csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    print(Counter((r['attiva_mW'],r['esito']) for r in rows),file=sys.stderr)
