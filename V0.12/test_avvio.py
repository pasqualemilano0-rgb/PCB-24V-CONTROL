import unittest,math
from avvio import Avvio,Memoria,Consensi
ok=Consensi(*([True]*8))
def x(t):
    return 1/(2+math.exp(3950*(1/298.15-1/(t+273.15))))
def tick(s,t,temp=25,hw=True):
    return s.campione(t,x(temp),x(25),hw,ok)
class Test(unittest.TestCase):
    def setUp(self):
        self.s=Avvio(Memoria(0,'PULITO'))
    def test_iniziale(self):
        self.assertEqual([tick(self.s,t) for t in range(0,20,5)],[False]*3+[True])
    def test_ignoto(self):
        for m in (None,Memoria(0,'ATTIVO'),Memoria(2,'PULITO'),Memoria(True,'PULITO')):
            self.assertEqual(Avvio(m).fase,'BLOCCO')
    def test_default(self):
        self.assertFalse(self.s.campione(0,x(25),x(25),True))
        self.assertEqual(self.s.fase,'BLOCCO')
    def test_caldo(self):
        for t in range(0,100,5):
            self.assertFalse(tick(self.s,t,55))
    def test_pausa(self):
        self.assertFalse(tick(self.s,0,80,False))
        s=Avvio(self.s.arresto(True,True))
        for t in range(0,30000,5):
            self.assertFalse(tick(s,t))
        self.assertTrue(tick(s,30000))
        self.assertFalse(tick(s,30005,80,False))
        self.assertEqual(s.fase,'BLOCCO')
    def test_arresto(self):
        self.assertEqual(Avvio(self.s.arresto()).fase,'BLOCCO')
    def test_timeout(self):
        tick(self.s,0)
        tick(self.s,6)
        self.assertEqual(self.s.fase,'BLOCCO')
    def test_evento_salvato(self):
        s=Avvio(Memoria(1,'PULITO'))
        tick(s,0,80,False)
        self.assertEqual(s.fase,'BLOCCO')
    def test_freddo_interrotto(self):
        tick(self.s,0,80,False)
        for t in range(5,30015,5):
            self.assertFalse(tick(self.s,t,55 if t==25000 else 25))
