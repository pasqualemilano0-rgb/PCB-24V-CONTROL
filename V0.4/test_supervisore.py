import unittest
from dataclasses import fields, replace
from itertools import product
from supervisore import Stato, Supervisore

OK = Stato(*([True]*len(fields(Stato))))

class TestConsenso(unittest.TestCase):
    def test_combinazioni(self):
        for bits in product((False,True),repeat=len(fields(Stato))):
            s = Supervisore()
            self.assertFalse(s.aggiorna(OK, richiesta=True))
            self.assertFalse(s.aggiorna(OK,riarmo=True))
            self.assertEqual(s.aggiorna(Stato(*bits),richiesta=True),all(bits))
            self.assertEqual(s.aggiorna(OK,richiesta=True),all(bits))
    def test_perdita_e_ripristino(self):
        for f in fields(Stato):
            for bad in (False,None,1,'OK'):
                s = Supervisore()
                s.aggiorna(OK,riarmo=True)
                self.assertTrue(s.aggiorna(OK,richiesta=True))
                self.assertFalse(s.aggiorna(replace(OK,**{f.name:bad}),richiesta=True))
                self.assertFalse(s.aggiorna(OK,richiesta=True))
                self.assertFalse(s.aggiorna(OK,riarmo=True,richiesta=True))
                self.assertFalse(s.aggiorna(OK,richiesta=True))
                self.assertFalse(s.aggiorna(OK,riarmo=True))
                self.assertTrue(s.aggiorna(OK,richiesta=True))
    def test_dati_assenti(self):
        for stato in (None,Stato(),{}):
            s = Supervisore()
            s.aggiorna(OK,riarmo=True)
            self.assertFalse(s.aggiorna(stato,richiesta=True))
            self.assertTrue(s.bloccato)
