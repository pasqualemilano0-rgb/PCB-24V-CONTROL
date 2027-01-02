import math,unittest
from dataclasses import replace,fields
from termica import Controllo,Consensi
OK=Consensi(*([True]*8))
def x(t):
    return 1/(2+math.exp(3950*(1/298.15-1/(t+273.15))))
class Test(unittest.TestCase):
    def setUp(self):
        self.s=Controllo()
        for t in range(30):
            self.assertFalse(self.s.aggiorna(t,x(25),x(25),True,OK))
        self.assertTrue(self.s.aggiorna(30,x(25),x(25),True,OK))
    def test_default(self):
        self.assertFalse(Controllo().aggiorna(0,x(20),x(25),True))
    def test_consensi(self):
        for f in fields(OK)[:-1]:
            s=Controllo()
            self.assertFalse(s.aggiorna(0,x(25),x(25),True,replace(OK,**{f.name:False})))
            self.assertEqual(s.stato,'BLOCCO')
    def test_guasti(self):
        for bad in (None,0,.5,float('nan'),float('inf'),True):
            for a,b in [(bad,x(25)),(x(25),bad)]:
                s=Controllo()
                self.assertFalse(s.aggiorna(0,a,b,True,OK))
                self.assertEqual(s.stato,'BLOCCO')
    def test_blocco(self):
        self.assertFalse(self.s.aggiorna(31,x(80),x(25),False,replace(OK,riavvio_validato=False)))
        self.assertEqual(self.s.stato,'BLOCCO')
    def test_ciclo(self):
        for t,temp,st in [(31,55,'SORVEGLIANZA'),(32,66,'PREALLARME')]:
            self.assertTrue(self.s.aggiorna(t,x(temp),x(25),True,OK))
            self.assertEqual(self.s.stato,st)
        self.assertFalse(self.s.aggiorna(33,x(25),x(74),False,OK))
        for t in range(34,75):
            self.assertFalse(self.s.aggiorna(t,x(52 if t==44 else 40),x(25),True,OK))
        self.assertTrue(self.s.aggiorna(75,x(25),x(25),True,OK))
        self.assertFalse(self.s.aggiorna(76,x(80),x(25),True,OK))
        self.assertEqual(self.s.stato,'BLOCCO')
        self.assertFalse(self.s.aggiorna(77,x(25),x(25),True,OK))
    def test_timeout(self):
        self.assertFalse(self.s.aggiorna(32,x(25),x(25),True,OK))
    def test_disaccordo(self):
        self.assertFalse(self.s.aggiorna(31,x(25),x(25),False,OK))
    def test_revoca(self):
        self.s.aggiorna(31,x(80),x(25),False,OK)
        self.assertFalse(self.s.aggiorna(32,x(25),x(25),True,replace(OK,riavvio_validato=False)))
        self.assertEqual(self.s.stato,'BLOCCO')

from tempfile import TemporaryDirectory
from pathlib import Path
from memoria import Persistente,inizializza

class Memoria(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p=Path(d.name)/'test.db'
        inizializza(self.p)
    def avvia(self):
        s=Persistente(self.p)
        self.addCleanup(s.chiudi)
        for t in range(30):
            self.assertFalse(s.aggiorna(t,x(25),x(25),True,OK))
        return s
    def test_interruzione(self):
        s=self.avvia()
        self.assertTrue(s.aggiorna(30,x(25),x(25),True,OK))
        s.chiudi()
        self.assertEqual(self.avvia().fase,'BLOCCO')
    def test_persistenza(self):
        s=self.avvia()
        self.assertFalse(s.aggiorna(30,x(80),x(25),False,OK))
        self.assertTrue(s.arresto(True))
        s=self.avvia()
        self.assertTrue(s.aggiorna(30,x(25),x(25),True,OK))
        self.assertFalse(s.aggiorna(31,x(80),x(25),False,OK))
        self.assertFalse(s.arresto(True))
        self.assertEqual(self.avvia().fase,'BLOCCO')
    def test_corruzione(self):
        self.p.write_bytes(b'errore')
        self.assertEqual(self.avvia().fase,'BLOCCO')
        self.p.unlink()
        self.assertEqual(self.avvia().fase,'BLOCCO')
    def test_scrittura_negata(self):
        s=self.avvia()
        s.db.execute('PRAGMA query_only=ON')
        self.assertFalse(s.aggiorna(30,x(25),x(25),True,OK))
        self.assertEqual(s.fase,'BLOCCO')
    def test_freddo(self):
        self.assertAlmostEqual(__import__('termica').temperatura(x(-40)),-40)
