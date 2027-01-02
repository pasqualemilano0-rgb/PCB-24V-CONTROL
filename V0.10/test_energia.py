import unittest
from dataclasses import replace
from energia import Caso, analizza, matrice

class Prove(unittest.TestCase):
    def test_intervallo(self):
        r=analizza(Caso())
        self.assertEqual(r['cadute'],0)
        self.assertAlmostEqual(r['margine_mj'],.16175)
        self.assertAlmostEqual(r['avvio_ms'],25.336)
    def test_freddo(self):
        self.assertEqual(analizza(Caso(volt=18,limite_ma=5))['esito'],'AVVIO_INSUFFICIENTE')
    def test_carica_iniziale(self):
        # Energia sufficiente per la pausa, insufficiente a caricare da 0 V.
        self.assertEqual(analizza(Caso(on_ms=27))['esito'],'PERDITA_STATO')
    def test_pausa_lunga(self):
        self.assertEqual(analizza(Caso(off_ms=3000))['cadute'],90)
    def test_perdite(self):
        self.assertEqual(analizza(Caso(pausa_mw=.5))['cadute'],90)
    def test_zero(self):
        self.assertEqual(analizza(Caso(capacita_uf=0))['cadute'],90)
    def test_picco(self):
        self.assertEqual(analizza(Caso(attiva_mw=300))['esito'],'AVVIO_INSUFFICIENTE')
    def test_consenso_v07(self):
        self.assertEqual(analizza(Caso(avvio_ms=30000))['esito'],'AVVIO_INSUFFICIENTE')
    def test_matrice(self):
        rows=list(matrice())
        self.assertEqual(len(rows),144)
        self.assertEqual(sum(r['esito']=='SOLO_BILANCIO_OK' for r in rows),44)
    def test_invalidi(self):
        for k,v in [('eta',0),('volt',float('nan')),('off_ms',-1),('v_min',3.3),('cicli',False)]:
            with self.assertRaises(ValueError):
                analizza(replace(Caso(),**{k:v}))
