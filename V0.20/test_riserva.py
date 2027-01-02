import unittest,sys
from tempfile import TemporaryDirectory
from pathlib import Path
from riserva import calcola,Caso,griglia
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.19'))
from banco import ciclo
from sequenza import Sequenza,OFF,nuovo

class Prove(unittest.TestCase):
    def test_matrice(self):
        rows=list(griglia())
        self.assertEqual(len(rows),2376)
        for r in rows:
            if r['esito']=='CANDIDATO':
                self.assertEqual(r['continuita'],89)
                self.assertGreater(r['saldo_mJ'],0)
                self.assertGreater(r['utile_mJ'],r['ponte_mJ'])
                self.assertLess(r['primo_ms'],100)
            if r['mA']==5:
                self.assertEqual(r['esito'],'POTENZA')

    def test_bilancio(self):
        r=calcola(Caso(uf=680))
        self.assertEqual(r['utile_mJ'],25.704)
        self.assertEqual(r['ponte_mJ'],20.8423)
        self.assertEqual(r['primo_ms'],74.385)
        self.assertEqual(r['esito'],'CANDIDATO')
        self.assertEqual(calcola(Caso(uf=470))['esito'],'CAPACITA')
        self.assertEqual(calcola(Caso(uf=1500))['esito'],'PRIMA_CARICA')
        self.assertLess(calcola(Caso(pausa=60))['saldo_mJ'],0)
        self.assertEqual(calcola(Caso(off=249))['esito'],'FINESTRA')
        self.assertEqual(calcola(Caso(off=750,on=250))['continuita'],0)

    def test_soglie(self):
        for uf,limite in ((680,37),(1000,34)):
            for p in range(30,61):
                self.assertEqual(calcola(Caso(uf=uf,pausa=p))['esito']=='CANDIDATO',p<=limite)

    def test_caduta(self):
        for quando in range(90):
            r=calcola(Caso(uf=680),quando)
            self.assertEqual((r['continuita'],r['esito']),(quando,'PERDITA'))

    def test_riavvio(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'stato'
            fase,u=ciclo(p,10)
            self.assertEqual(fase,'FINE')
            self.assertEqual([i for i,x in enumerate(u) if x[2]],list(range(269,289)))
            k=Sequenza(p)
            self.assertEqual(k.pausa,0)
            for i in range(249):
                self.assertEqual(k.tick(i,24,0,ok=True,wd=True,zero=True,hw=True),OFF)
            self.assertEqual(k.tick(249,24,0,richiesta=True,pronto=True,ok=True,wd=True,zero=True,hw=True),OFF)
            self.assertEqual(k.fase,'BLOCCO')
            for i in range(250,305):
                p=Path(d)/str(i)
                ciclo(p,10,taglio=i)
                self.assertEqual(Sequenza(p).fase,'BLOCCO')

    def test_dati(self):
        for kw in (dict(ma=-1),dict(scarica=1.1),dict(cicli=True),dict(uf=float('nan')),
                   dict(alto=6),dict(utile=0),dict(pausa=.1)):
            with self.assertRaises(ValueError):
                calcola(Caso(**kw))
