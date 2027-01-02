from modello import pausa,reset,verifica_ciclo
from verifica_reti import controlla
from itertools import product
from pathlib import Path
import csv,sys

if not __debug__: raise RuntimeError('Disattivare -O')
out=Path(sys.argv[1])
controlla(out)
for e in (.8,.84,.9):
    assert pausa(False,e)<30<pausa(True,e)
    assert verifica_ciclo(False,e,24,10,500,680)[1]['esito']=='CANDIDATO'
    assert verifica_ciclo(True,e,24,10,500,680)[1]['esito']!='CANDIDATO'
    assert verifica_ciclo(False,e,24,10,250,680)[1]['esito']!='CANDIDATO'
assert abs(pausa(False,.84)-25.8762)<.0001
for v,r,c in product((4.75,5.25),(46.53,47.47),(5,20,100,200)):
    assert reset(v,r,10,c)<20
    assert reset(v,r,35,c) is None
with open(out/'cicli.csv') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==1296
for row in rows:
    if row['esito']=='CANDIDATO':
        assert float(row['saldo_mJ'])>0 and float(row['margine_avvio_mJ'])>0
    if row['mA']=='5': assert row['esito']=='POTENZA'
print('Scenari candidati:',sum(r['esito']=='CANDIDATO' for r in rows))
