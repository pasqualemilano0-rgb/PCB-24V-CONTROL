"""Integrazione temporale sintetica delle versioni 0.16 e 0.17."""
import csv,sys
from tempfile import TemporaryDirectory
from pathlib import Path
from prova import Interblocco,nuovo,feedback,root
sys.path.insert(0,str(root/'V0.16'))
from verifica import passo

def durata(d):
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'stato'
        nuovo(path)
        k=Interblocco(path)
        stato=(False,False,False)
        run=[]
        for t in range(90):
            a=24
            b=24 if 5+d<=t<31+d else 0
            req,arm=k.passo(t,feedback(a,b),5<=t<30,True,True,not stato[0] or t>=31)
            clk=t==14+d
            stato=passo(stato,clk,arm,True,0 if arm else 2)
            if stato[0]: run.append(t)
        assert k.fase=='FINE' and run==list(range(14+d,30))
        return run[0],len(run)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Disattivare -O')
    print('V,mA,risposta_ms,primo_fronte_caldo_ms,entro_100ms,durata_RUN_ms')
    for d in (1,3,5,10):
        ritardo,dur=durata(d)
        with open(sys.argv[1]) as f:
            for r in csv.DictReader(f):
                if not r['pronto_ms']: continue
                t=float(r['pronto_ms'])+ritardo
                print(f"{r['V']},{r['mA']},{d},{t:.3f},{int(t<100)},{dur}")
