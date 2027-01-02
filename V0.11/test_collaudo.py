import csv,unittest,tempfile
from pathlib import Path
from collaudo import CAMPI,confronto,sequenza,verifica_prove

class Prove(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p=Path(d.name)/'prove.csv'
        self.rows=[]
        for lato in ['SX','DX']:
            for stato in ['sano','aperto','parziale']:
                file=lato+stato+'.csv'
                (self.p.parent/file).write_text('dato sintetico')
                self.rows.append(['test','ECU','LED',lato,stato,int(stato=='sano'),int(stato!='sano'),0,60,5,10,file])
    def verifica(self):
        with self.p.open('w',newline='') as f:
            csv.writer(f).writerows([CAMPI]+self.rows)
        return verifica_prove(self.p)
    def test_sintetico(self):
        self.assertIn('nessuna autorizzazione',self.verifica())
    def test_rifiuta(self):
        for i,v in [(6,0),(7,1),(8,100),(9,'nan'),(9,10),(10,0),(11,'manca.csv'),(0,'altro'),(11,'../x.csv')]:
            with self.subTest(i=i,v=v):
                old=self.rows[-1][i]
                self.rows[-1][i]=v
                with self.assertRaises(ValueError):
                    self.verifica()
                self.rows[-1][i]=old
    def test_incompleto(self):
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.verifica()
    def test_duplicato(self):
        self.rows[-1]=self.rows[0]
        with self.assertRaises(ValueError):
            self.verifica()
    def test_tempi(self):
        sequenza()
        rows=list(confronto())
        self.assertEqual(len(rows),288)
        self.assertFalse(any(r['consenso_primo'] for r in rows))
        self.assertEqual(sum(r['entro_100'] for r in rows if r['reset']=='V0.11_max'),120)
        self.assertFalse(any(r['entro_100'] for r in rows if r['reset']=='V0.7_min'))
