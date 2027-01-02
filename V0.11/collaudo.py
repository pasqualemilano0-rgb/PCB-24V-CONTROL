"""Confronto temporale offline. Nessun comando al veicolo."""
import csv,sys,math
from pathlib import Path
from itertools import product
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'V0.10'),str(ROOT/'V0.7')]
from energia import matrice
from termica import Consensi,Controllo

def confronto():
    for row in matrice():
        for versione,ritardo in [('V0.7_min',150),('V0.11_max',28)]:
            boot=row['avvio_ms']
            pronto=None if boot is None else round(boot+ritardo,3)
            yield dict(**row,reset=versione,stima_ms=pronto,
                entro_100=pronto is not None and pronto<100,
                consenso_primo=False if pronto is None else pronto+30000<100)

def sequenza():
    # Tutti i consensi sono sintetici. Verifica una catena di avvii a freddo.
    ok=Consensi(*([True]*8))
    for on in (250,500,750):
        for _ in range(90):
            s=Controllo()
            for ms in range(0,on,10):
                if s.aggiorna(ms/1000,1/3,1/3,True,ok):
                    raise RuntimeError('consenso inatteso durante avvio a freddo')

CAMPI='trattore ecu fanale lato stato luce_ok errore_oem impulso_nativo primo_ms prelievo_ma limite_ma traccia'.split()
def verifica_prove(path):
    seen=set()
    profili=set()
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=CAMPI:
            raise ValueError('intestazione')
        for r in reader:
            if None in r or any(not v or not v.strip() for v in r.values()):
                raise ValueError('campo assente')
            profili.add(tuple(r[k].strip() for k in CAMPI[:3]))
            key=r['lato'],r['stato']
            if key in seen or key[0] not in ('SX','DX') or key[1] not in ('sano','aperto','parziale'):
                raise ValueError('caso duplicato o ignoto')
            seen.add(key)
            sano=key[1]=='sano'
            if (r['luce_ok'],r['errore_oem'])!=(('1','0') if sano else ('0','1')):
                raise ValueError('luce o diagnostica incompatibile')
            if r['impulso_nativo']!='0':
                raise ValueError('profilo nativo o sconosciuto')
            t,i,lim=(float(r[k]) for k in CAMPI[8:11])
            if not all(math.isfinite(x) for x in (t,i,lim)) or not (0<=i<lim and 0<=t<100):
                raise ValueError('corrente o ritardo')
            ref=Path(r['traccia'])
            if ref.is_absolute() or '..' in ref.parts or ref.suffix!='.csv':
                raise ValueError('riferimento non valido')
            trace=(path.parent/ref).resolve()
            if not trace.is_relative_to(path.parent.resolve()) or not trace.is_file() or trace==path.resolve() or trace.stat().st_size==0:
                raise ValueError('traccia assente')
    if len(seen)!=6 or len(profili)!=1:
        raise ValueError('serie incompleta o profili diversi')
    return 'Riepilogo coerente. Tracce da esaminare, nessuna autorizzazione.'

if __name__=='__main__':
    if len(sys.argv)>1:
        try:
            print(verifica_prove(Path(sys.argv[1])))
        except (ValueError,OSError,csv.Error) as e:
            sys.exit('BLOCCO: '+str(e))
    else:
        sequenza()
        rows=list(confronto())
        w=csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        print(Counter((r['reset'],r['entro_100'],r['consenso_primo']) for r in rows),file=sys.stderr)
