import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from banco import ciclo
from sequenza import Sequenza,OFF,nuovo

class Prove(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p=Path(d.name)

    def bloccato(self,p):
        k=Sequenza(p)
        self.assertEqual(k.fase,'BLOCCO')
        self.assertEqual(k.tick(0,24,0),OFF)
        k.chiudi()

    def test_durate(self):
        for d in range(1,37):
            p=self.p/str(d)
            fase,u=ciclo(p,d)
            self.assertEqual(fase,'FINE')
            self.assertEqual([i for i,x in enumerate(u) if x[2]],list(range(259+d,279+d)))
            self.assertEqual(sum(x[1] for x in u),25)
            k=Sequenza(p)
            self.assertEqual(k.fase,'VERIFICA')
            k.chiudi()

    def test_timeout(self):
        for d in (37,40,41,90):
            p=self.p/str(d)
            fase,u=ciclo(p,d)
            self.assertEqual(fase,'BLOCCO')
            self.assertFalse(any(x[2] for x in u))
            self.bloccato(p)

    def test_guasti(self):
        for err in ('ok','wd','hw','zero','adc','ritardo','richiesta','pronto'):
            for t in range(250,287):
                p=self.p/f'{err}{t}'
                fase,u=ciclo(p,1,err,t)
                if err=='richiesta' and t==250:
                    self.assertEqual(u[t],OFF)
                    t+=1  # Il primo riscontro inatteso arriva al campione successivo.
                self.assertEqual((fase,len(u),u[-1]),('BLOCCO',t+1,OFF),(err,t))
                self.bloccato(p)

    def test_interruzioni(self):
        for t in range(245,287):
            p=self.p/str(t)
            ciclo(p,taglio=t)
            self.bloccato(p)

    def test_pausa(self):
        p=self.p/'prima'
        nuovo(p)
        k=Sequenza(p)
        for t in range(250):
            self.assertEqual(k.tick(t,24,0,richiesta=t==249,pronto=True,
                                    wd=True,hw=True,zero=True,ok=True),OFF)
        self.assertEqual(k.fase,'BLOCCO')
        self.bloccato(p)
