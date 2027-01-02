"""Bilancio energetico di studio. Nessun comando alla centralina."""
from dataclasses import dataclass
from itertools import product
from math import isfinite
import csv
import sys

@dataclass(frozen=True)
class Caso:
    volt: float = 24
    limite_ma: float = 10
    on_ms: int = 500
    off_ms: int = 500
    attiva_mw: float = 60
    pausa_mw: float = 0.1
    capacita_uf: float = 100
    frazione: float = .7
    eta: float = .75
    eta_carica: float = .85
    caduta_v: float = 2
    iq_ma: float = .5
    boot_mj: float = 1
    avvio_ms: int = 15
    v_max: float = 3.3
    v_min: float = 2.2
    cicli: int = 90

def analizza(c):
    if not all(type(v) in (float,int) and isfinite(v) and v>=0 for v in vars(c).values()):
        raise ValueError('parametri non validi')
    if not (c.volt>c.caduta_v and c.v_max>c.v_min>0 and c.on_ms>0 and c.cicli>=1
            and type(c.cicli) is int and all(0<x<=1 for x in (c.frazione,c.eta,c.eta_carica))):
        raise ValueError('campo di calcolo')
    # mW, mJ, ms. Riserva separata, non in parallelo alle uscite.
    bus=c.volt-c.caduta_v
    netto=bus*(c.limite_ma-c.iq_ma)*c.eta-c.attiva_mw
    capacita=c.capacita_uf*c.frazione*(c.v_max**2-c.v_min**2)/2000
    pausa=c.pausa_mw*c.off_ms/1000
    minimo=2000*pausa/(c.frazione*(c.v_max**2-c.v_min**2))
    t_boot=c.avvio_ms+1000*c.boot_mj/netto if netto>0 else None
    fondo=c.capacita_uf*c.frazione*c.v_min**2/2000
    energia=-fondo
    cadute=0
    prima=None
    for ciclo in range(c.cicli):
        if t_boot is None or t_boot>=c.on_ms:
            return dict(esito='AVVIO_INSUFFICIENTE',avvio_ms=None if t_boot is None else round(t_boot,3),
                        min_uf=round(minimo,2),cadute=None,margine_mj=None)
        # L'elettronica attiva si riavvia ad ogni fronte, anche se la memoria resta alimentata.
        disponibile=netto*(c.on_ms-t_boot)/1000*c.eta_carica
        energia=min(capacita,energia+disponibile)
        if ciclo==0:
            prima=energia-pausa
        if energia<=pausa and pausa>0:
            cadute+=1
        energia=-fondo if energia<=pausa and pausa>0 else max(0,energia-pausa)
    return dict(esito='PERDITA_STATO' if cadute else 'SOLO_BILANCIO_OK',
                avvio_ms=round(t_boot,3),min_uf=round(minimo,2),cadute=cadute,margine_mj=round(prima,6))

def matrice():
    for v,i,(on,off),p in product((18,24,28,32),(5,10,20),((250,750),(500,500),(750,250)),(.1,.5,60,300)):
        c=Caso(volt=v,limite_ma=i,on_ms=on,off_ms=off,pausa_mw=p)
        yield dict(V=v,limite_mA=i,on_ms=on,off_ms=off,pausa_mW=p,**analizza(c))

if __name__=='__main__':
    rows=list(matrice())
    out=csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
