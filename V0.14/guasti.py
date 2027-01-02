"""Simulazione discreta su carichi sintetici. Nessuna uscita hardware."""
import sys,math,csv
from dataclasses import fields,replace
from itertools import product
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.12'))
from avvio import Avvio,Consensi,Memoria

OK=Consensi(*([True]*8))
def ntc(t):
    return 1/(2+math.exp(3950*(1/298.15-1/(t+273.15))))

def elettrici():
    difetti=[f.name for f in fields(OK) if f.name!='riavvio_validato']
    difetti+=['q_aperta','q_corto','r_aperta','r_corto','reset','ritardo','tq','tr']
    for guasto,istante in product(difetti,(0,10,20,110)):
        s=Avvio(Memoria(0,'PULITO'))
        for ms in range(0,istante,5):
            s.campione(ms,ntc(25),ntc(25),True,OK)
        q,r=ntc(25),ntc(25)
        if guasto=='tq': q=ntc(80)
        if guasto=='tr': r=ntc(80)
        if guasto.startswith('q_'): q=.5 if guasto.endswith('aperta') else 0
        if guasto.startswith('r_'): r=.5 if guasto.endswith('aperta') else 0
        if guasto=='ritardo' and not istante:
            continue
        t=istante+10 if guasto=='ritardo' else istante
        ok=replace(OK,**{guasto:False}) if hasattr(OK,guasto) else OK
        if s.campione(t,q,r,guasto not in ('reset','tq','tr'),ok):
            raise ValueError(guasto)
        if s.campione(t+5,ntc(25),ntc(25),True,OK):
            raise ValueError('ripartenza '+guasto)
        yield guasto,istante,s.fase

def termico(v,amb,rth,ritardo,soglia,modo):
    # Modello RC equivalente di R12 e inerzia della sonda, a passi di 5 ms.
    temp=sonda=amb
    peak=amb
    corrente=.857+(1.094-.857)*(v-18)/14
    potenza=15*corrente**2 if modo=='impulsi' else 15*(v/15.22)**2
    a=1-math.exp(-.005/(rth*2))
    b=1-math.exp(-.005/ritardo)
    scatto=None
    for ms in range(0,60000,5):
        if scatto is None and sonda>=soglia:
            scatto=ms
        alimentato=scatto is None or modo=='corto_totale'
        if modo=='taglio_ipotetico' and ms>=30:
            alimentato=False
        attivo=alimentato and (modo!='impulsi' or 100<=ms%500<120)
        temp+=(amb+rth*potenza*attivo-temp)*a
        peak=max(peak,temp)
        sonda+=(temp-sonda)*b
        if temp>=150:
            break
    return dict(V=v,amb_C=amb,Rth_K_W=rth,ritardo_s=ritardo,soglia_C=soglia,
                modo=modo,sgancio_richiesto_ms=scatto,picco_C=round(peak,2),
                esito='TAGLIO_IPOTETICO' if modo=='taglio_ipotetico' else 'LIMITE_MODELLO' if temp>=150 else
                'NON_INTERROMPIBILE' if modo=='corto_totale' else
                'SGANCIO' if scatto is not None else 'NESSUNO_SCATTO')

def matrice():
    for args in product((18,24,28,32),(25,45),(10,30),(.1,2),(71.8,74.44),
                        ('impulsi','continuo','corto_totale','taglio_ipotetico')):
        yield termico(*args)

if __name__=='__main__':
    print('Iniezioni:',Counter(r[2] for r in elettrici()),file=sys.stderr)
    rows=list(matrice())
    print(Counter((r['modo'],r['esito']) for r in rows),file=sys.stderr)
    writer=csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
