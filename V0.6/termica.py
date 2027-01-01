"""Modello offline. Nessun comando fisico."""
import math
from dataclasses import dataclass, fields

@dataclass(frozen=True)
class Consensi:
    profilo_validato: bool = False
    assenza_impulso_nativo: bool = False
    diagnostica_ok: bool = False
    alimentazione_ok: bool = False
    autotest_mosfet_ok: bool = False
    watchdog_ok: bool = False
    feedback_ok: bool = False
    riavvio_validato: bool = False

def temperatura(x):
    if type(x) not in (int,float) or not 0.01 < x < 9.31/19.31:
        raise ValueError('NTC fuori scala')
    return 1/(1/298.15+math.log(x/(1-2*x))/3950)-273.15

class Controllo:
    def __init__(self):
        self.eventi = 0
        self.ultimo = self.freddo = None
        self.stato = 'ATTESA'
        self.log = []

    def cambia(self,t,stato):
        if stato != self.stato:
            self.log.append((t,stato))
            self.stato = stato
        return False

    def aggiorna(self,t,q,r,hw,ok=Consensi()):
        if self.stato=='BLOCCO':
            return False
        if (type(t) not in (int,float) or not math.isfinite(t) or t<0
                or self.ultimo is not None and not 0<t-self.ultimo<=1
                or type(hw) is not bool or type(ok) is not Consensi):
            return self.cambia(t,'BLOCCO')
        self.ultimo=t
        try:
            temp=max(temperatura(q),temperatura(r))
        except ValueError:
            return self.cambia(t,'BLOCCO')
        if not all(getattr(ok,f.name) is True for f in fields(ok) if f.name!='riavvio_validato'):
            return self.cambia(t,'BLOCCO')
        if self.eventi and ok.riavvio_validato is not True:
            return self.cambia(t,'BLOCCO')
        if not hw and temp<70:
            return self.cambia(t,'BLOCCO')
        if not hw or temp>=75:
            if self.stato!='RAFFREDDAMENTO':
                self.eventi+=1
            self.freddo=None
            if self.eventi>=2 or ok.riavvio_validato is not True:
                return self.cambia(t,'BLOCCO')
            return self.cambia(t,'RAFFREDDAMENTO')
        if self.stato in ('ATTESA','RAFFREDDAMENTO'):
            if temp>=50:
                self.freddo=None
                return False
            if self.freddo is None:
                self.freddo=t
            if t-self.freddo<30:
                return False
        self.cambia(t,'PREALLARME' if temp>=65 else 'SORVEGLIANZA' if temp>=50 else 'PRONTO')
        return True
