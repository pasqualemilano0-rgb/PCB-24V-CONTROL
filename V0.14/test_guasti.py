import unittest
from guasti import elettrici,matrice,termico,Counter
class Test(unittest.TestCase):
    def test_iniezioni(self):
        self.assertEqual(Counter(r[2] for r in elettrici()),{'BLOCCO':51,'RECUPERO':8})
    def test_inerzia(self):
        def caso(t):
            return termico(32,25,30,t,74.44,'continuo')
        self.assertGreater(caso(2)['picco_C'],caso(.1)['picco_C'])
        self.assertGreater(caso(2)['picco_C'],120)
    def test_corto(self):
        r=termico(24,25,10,.1,71.8,'corto_totale')
        self.assertIsNotNone(r['sgancio_richiesto_ms'])
        self.assertEqual(r['esito'],'LIMITE_MODELLO')
    def test_taglio(self):
        for r in matrice():
            if r['modo']=='taglio_ipotetico':
                self.assertLessEqual(r['picco_C']-r['amb_C'],1.01)
    def test_matrice(self):
        self.assertEqual(Counter(r['esito'] for r in matrice()),
                         dict(LIMITE_MODELLO=64,SGANCIO=64,NESSUNO_SCATTO=64,TAGLIO_IPOTETICO=64))
