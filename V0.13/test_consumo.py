import unittest
from consumo import Caso,valuta,matrice

class Test(unittest.TestCase):
    def test_base(self):
        r=valuta(Caso())
        self.assertAlmostEqual(r['pronto_ms'],91.725)
        self.assertAlmostEqual(r['margine_mJ'],.13175)
    def test_capacita_ingresso(self):
        self.assertEqual(valuta(Caso(),cin=15)['esito'],'TEMPO')
    def test_riserva(self):
        self.assertEqual(valuta(Caso(pausa_mw=.5))['esito'],'RISERVA')
    def test_reset(self):
        self.assertEqual(valuta(Caso(),reset=150)['esito'],'TEMPO')
    def test_sottopotenza(self):
        self.assertEqual(valuta(Caso(volt=18,limite_ma=5))['esito'],'POTENZA')
    def test_scrittura(self):
        self.assertEqual(valuta(Caso(),salva=.2)['esito'],'RISERVA')
    def test_invalido(self):
        with self.assertRaises(ValueError):
            valuta(Caso(eta=float('nan')))
    def test_matrice(self):
        rows=list(matrice())
        self.assertEqual(len(rows),288)
        for p in (30,60):
            self.assertEqual(sum(r['esito']=='CANDIDATO' and r['attiva_mW']==p for r in rows),32)
