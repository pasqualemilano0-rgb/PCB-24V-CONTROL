"""Simulatore offline monoprocesso. Nessuna uscita fisica."""
import sqlite3
from pathlib import Path

def nuovo(path):
    Path(path).touch(exist_ok=False)
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE stato(id INTEGER PRIMARY KEY CHECK(id=1),fase TEXT NOT NULL)')
        db.execute("INSERT INTO stato VALUES(1,'PULITO')")
    db.close()

def riscontro(adc):
    if type(adc) is int:
        if 200<=adc<=310:
            return 'RIPOSO'
        if 510<=adc<=630:
            return 'ECCITATO'
    return 'ERRORE'

class Interblocco:
    def __init__(self,path):
        self.fase='BLOCCO'
        self.db=self.ultimo=None
        self.n=0
        try:
            self.db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=rw',uri=True,timeout=0)
            self.db.execute('PRAGMA synchronous=FULL')
            self.scrivi('PULITO','SESSIONE')
            self.fase='VERIFICA'
        except (sqlite3.Error,OSError,ValueError):
            self.chiudi()

    def scrivi(self,prima,dopo):
        with self.db:
            if self.db.execute('UPDATE stato SET fase=? WHERE id=1 AND fase=?',(dopo,prima)).rowcount!=1:
                raise ValueError('stato non valido')

    def chiudi(self):
        self.fase='BLOCCO'
        if self.db is not None:
            self.db.close()
            self.db=None

    def stop(self,pulito=False):
        self.fase='BLOCCO'
        try:
            self.scrivi('SESSIONE','PULITO' if pulito else 'GUASTO')
            if pulito:
                self.fase='FINE'
        except (sqlite3.Error,ValueError):
            pass
        finally:
            self.db.close()
            self.db=None
        return False,False

    def passo(self,ms,adc,richiesta,consensi,wd,zero):
        if self.db is None:
            return False,False
        fb=riscontro(adc)
        if (type(ms) is not int or ms<0 or (self.ultimo is not None and ms-self.ultimo!=1)
            or consensi is not True or wd is not True or type(richiesta) is not bool
            or type(zero) is not bool or fb=='ERRORE' or
            (self.fase!='ATTIVO' and not zero)):
            return self.stop()
        self.ultimo=ms
        if self.fase=='VERIFICA':
            if richiesta or fb!='RIPOSO':
                return self.stop()
            self.n+=1
            if self.n>=5:
                self.fase='PRONTO'
        elif self.fase=='PRONTO':
            if fb!='RIPOSO':
                return self.stop()
            if richiesta:
                self.fase='PRESA'
                self.inizio,self.n=ms,0
        elif self.fase=='ATTIVO':
            if fb!='ECCITATO' or ms-self.inizio>20:
                return self.stop()
            if not richiesta:
                self.fase='SCARICA'
                self.inizio=ms
        elif self.fase=='SCARICA':
            if richiesta or fb!='ECCITATO':
                return self.stop()
            self.fase='RILASCIO'
            self.inizio,self.n=ms,0
        elif self.fase in ('PRESA','RILASCIO'):
            presa=self.fase=='PRESA'
            if richiesta!=presa or ms-self.inizio>40:
                return self.stop()
            atteso='ECCITATO' if presa else 'RIPOSO'
            self.n=self.n+1 if fb==atteso else 0
            if self.n>=5:
                if not presa:
                    return self.stop(True)
                self.fase='ATTIVO'
                self.inizio=ms
        else:
            return self.stop()
        return self.fase in ('PRESA','ATTIVO','SCARICA'), self.fase=='ATTIVO'
