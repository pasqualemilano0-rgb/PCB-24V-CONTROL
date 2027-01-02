import unittest
from itertools import product
from bilancio import budget,calcola,Caso
from verifica import soglia

class Pausa(unittest.TestCase):
    def test_sonde(self):
        for na in (0,10,50,100,250):
            a,b=soglia(13700,na*1e-9)
            self.assertTrue(65<a<b<75)
            self.assertLess(soglia(9880,na*1e-9)[1],-40)
        self.assertIsNone(soglia(9880,500e-9))

    def test_risparmio(self):
        for stress,ldo in product((False,True),repeat=2):
            prima=sum(budget(False,stress,ldo).values())
            dopo=sum(budget(True,stress,ldo).values())
            self.assertLess(dopo,prima)
            self.assertEqual(dopo<=30,not (stress or ldo))

    def test_capacita(self):
        for stress in (False,True):
            p=sum(budget(True,stress,False).values())
            validi=[u for u in range(300,1600)
                    if calcola(Caso(uf=u,pausa=p))['esito']=='CANDIDATO']
            self.assertEqual(validi,[] if stress else list(range(532,1323)))
            self.assertNotEqual(calcola(Caso(uf=680,pausa=p,on=250,off=750))['esito'],'CANDIDATO')

    def test_oc_timer(self):
        from math import log
        for v,a,b,e in product((4.75,5.25),(.999,1.001),(.999,1.001),(-.002,.002)):
            soglia=v*100*b/(290*a+100*b)+e
            self.assertGreater(soglia/(1.01*1.002),1.161)
            ref=v*100*b/(150*a+100*b)+e
            for r,c,start,out in product((.999,1.001),(.95,1.05),(0,.1),(.97*v,v)):
                t=49.9*r*c*log((out-start)/(out-ref))
                self.assertTrue(20<t<29.5)

    def test_finestra(self):
        for segni in product((-1,1),repeat=8):
            a,b,c,d,e,f,g,h=segni
            fattore=2.5*10*(1+c*.01)/(1+a*.01+27*(1+b*.01)+10*(1+c*.01))
            for v in (3.135,3.465):
                lo=13.7*(1+d*.01)
                hi=21*(1+e*.01)
                minima=(v*lo/(270*(1+f*.01)+lo)+g*.002)/fattore
                massima=(v*hi/(270*(1+h*.01)+hi)-g*.002)/fattore
                self.assertTrue(.2<minima<.3<massima<.6)

    def test_conversione(self):
        from alimentazione import valuta
        for stress in (False,True):
            self.assertAlmostEqual(valuta(stress,.66)[2],sum(budget(True,stress,True).values()))
        self.assertIsNone(valuta(True,1)[1])
        self.assertGreater(valuta(False,.85)[2],30)
        self.assertLess(valuta(False,.90)[2],30)
        self.assertAlmostEqual(valuta(False,valuta(False,1)[1])[2],30)
