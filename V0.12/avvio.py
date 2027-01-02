"""Simulatore offline. Nessun accesso a GPIO o abilitazione della potenza."""
import sys
from pathlib import Path
from dataclasses import dataclass, fields
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.7'))
from termica import Consensi, temperatura

@dataclass(frozen=True)
class Memoria:
    eventi: int
    fase: str

class Avvio:
    def __init__(self, salvato=None):
        self.ultimo=self.inizio=None
        self.fase='BLOCCO'
        self.eventi=2
        if type(salvato) is Memoria and type(salvato.eventi) is int:
            if salvato in (Memoria(0,'PULITO'),Memoria(1,'RECUPERO'),Memoria(1,'PULITO')):
                self.eventi=salvato.eventi
                self.fase='RECUPERO' if salvato.fase=='RECUPERO' else 'TEST'

    def arresto(self,spento=False,registro_ok=False):
        if spento is not True or registro_ok is not True or self.fase=='BLOCCO':
            self.fase='BLOCCO'
        stato='PULITO' if self.fase in ('TEST','PRONTO') else self.fase
        self.fase='BLOCCO'
        return Memoria(self.eventi,stato)

    def campione(self,ms,q,r,hw,ok=Consensi()):
        if self.fase=='BLOCCO':
            return False
        def blocca():
            self.fase='BLOCCO'
            return False
        if type(ms) is not int or ms<0 or (self.ultimo is not None and not 0<ms-self.ultimo<=5):
            return blocca()
        self.ultimo=ms
        if type(hw) is not bool or type(ok) is not Consensi or any(
                getattr(ok,f.name) is not True for f in fields(ok) if f.name!='riavvio_validato'):
            return blocca()
        try:
            t=max(temperatura(q),temperatura(r))
        except (ValueError,ArithmeticError):
            return blocca()
        if self.eventi and ok.riavvio_validato is not True:
            return blocca()
        if not hw and t<70:
            return blocca()
        if not hw or t>=75:
            if self.fase!='RECUPERO':
                self.eventi+=1
            if self.eventi>=2 or ok.riavvio_validato is not True:
                return blocca()
            self.fase='RECUPERO'
            self.inizio=None
            return False
        if self.fase!='PRONTO':
            if t>=50:
                self.inizio=None
                return False
            if self.inizio is None:
                self.inizio=ms
            if ms-self.inizio < (30000 if self.fase=='RECUPERO' else 15):
                return False
            self.fase='PRONTO'
        return True
