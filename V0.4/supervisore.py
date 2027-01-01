"""Modello offline del consenso esterno. Nessun accesso a GPIO."""
from dataclasses import dataclass, fields

@dataclass(frozen=True)
class Stato:
    profilo_validato: bool = False
    assenza_impulso_nativo_verificata: bool = False
    diagnostica_fanale_ok: bool = False
    temperatura_ok: bool = False
    alimentazione_ok: bool = False
    sensori_ok: bool = False
    autotest_q1_q2_ok: bool = False
    feedback_contatto_ok: bool = False
    watchdog_ok: bool = False

class Supervisore:
    def __init__(self):
        self.bloccato = True

    def aggiorna(self, stato, *, richiesta=False, riarmo=False):
        valido = type(stato) is Stato and all(
            getattr(stato, f.name) is True for f in fields(Stato))
        if not valido or type(richiesta) is not bool or type(riarmo) is not bool:
            self.bloccato = True
        elif riarmo:
            self.bloccato = richiesta
            return False
        return valido and not self.bloccato and richiesta is True
