"""Simulatore a passi di 1 ms. Nessuna uscita fisica."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'V0.18'),str(root/'V0.16')]
from verifica import passo
from prova import feedback, Interblocco, nuovo, Caso, valuta
from contatto import riscontro
from avvio import Avvio, Consensi, Memoria

OFF=(False,False,False)

class Sequenza(Interblocco):
    def __init__(self,path):
        super().__init__(path)
        self.ff=OFF
        self.pausa=0

    def guasto(self):
        self.ff=OFF
        if self.db is not None:
            self.stop()
        return OFF

    def tick(self,t,a,b,*,richiesta=False,ok=False,wd=False,zero=None,pronto=False,hw=False):
        if self.db is None:
            return OFF
        adc=feedback(a,b)
        if (type(t) is not int or t<0 or (self.ultimo is not None and t!=self.ultimo+1)
            or any(type(x) is not bool for x in (richiesta,zero,pronto))
            or ok is not True or wd is not True or hw is not True or adc is None
            or (self.fase!='ATTIVO' and not zero)
            or (self.fase not in ('VERIFICA','PRONTO') and not pronto)):
            return self.guasto()
        clk=False
        if self.fase in ('PREPARA','ATTIVO'):
            if riscontro(adc)!='ECCITATO':
                return self.guasto()
            self.ultimo=t
            if self.fase=='PREPARA':
                if not richiesta:
                    return self.guasto()
                if t-self.inizio==5:
                    self.fase='ATTIVO'
                    self.inizio=t
                    clk=True
            else:
                dt=t-self.inizio
                if zero or richiesta!=(dt<20):
                    return self.guasto()
                if dt==20:
                    self.fase='SCARICA'
            req=True
            arm=self.fase!='SCARICA'
        else:
            if richiesta and (not pronto or self.pausa<250) and self.fase!='PRESA':
                return self.guasto()
            req,arm=super().passo(t,adc,richiesta,ok,wd,zero)
            if self.fase=='ATTIVO':
                self.fase='PREPARA'
        self.pausa=0 if arm else self.pausa+1
        zona=2 if self.pausa>=250 else (0 if arm else 1)
        self.ff=passo(self.ff,clk,arm,hw,zona)
        if self.ff[0]!=(self.fase=='ATTIVO'):
            return self.guasto()
        return req,arm,self.ff[0]
