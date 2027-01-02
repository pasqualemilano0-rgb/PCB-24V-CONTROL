"""Simulatore offline monoprocesso. Nessuna uscita fisica."""
import sqlite3
from pathlib import Path
from termica import Controllo, Consensi

def inizializza(path):
    Path(path).touch(exist_ok=False)
    db=sqlite3.connect(path)
    try:
        with db:
            db.execute('CREATE TABLE stato(id INTEGER PRIMARY KEY CHECK(id=1), eventi INTEGER, fase TEXT)')
            db.execute("INSERT INTO stato VALUES (1,0,'ATTESA')")
            db.execute('CREATE TABLE registro(id INTEGER PRIMARY KEY, fase TEXT, eventi INTEGER)')
    finally:
        db.close()

class Persistente:
    def __init__(self,path):
        self.c=Controllo()
        self.db=None
        self.fase='BLOCCO'
        try:
            self.db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=rw',uri=True,timeout=0)
            self.db.execute('PRAGMA synchronous=FULL')
            self.db.execute('BEGIN IMMEDIATE')
            n,f=self.db.execute('SELECT eventi,fase FROM stato WHERE id=1').fetchone()
            if (n,f) not in ((0,'ATTESA'),(1,'RAFFREDDAMENTO')):
                raise ValueError('archivio non abilitabile')
            self.c.eventi=n
            self.c.stato=f
            self.salva('SESSIONE')
        except (sqlite3.Error,ValueError,TypeError,OSError):
            self.chiudi()

    def salva(self,f):
        with self.db:
            self.db.execute('INSERT INTO registro(fase,eventi) VALUES (?,?)',(f,self.c.eventi))
            if self.db.execute('UPDATE stato SET fase=?,eventi=? WHERE id=1',(f,self.c.eventi)).rowcount!=1:
                raise ValueError('stato assente')
        self.fase=f

    def aggiorna(self,t,q,r,hw,ok=Consensi()):
        if self.db is None or self.fase=='BLOCCO':
            return False
        enable=self.c.aggiorna(t,q,r,hw,ok)
        if self.c.stato=='BLOCCO':
            f='BLOCCO'
        elif enable:
            f='ATTIVO'
        else:
            f='SESSIONE'
        try:
            if f!=self.fase or self.c.eventi!=getattr(self,'precedente',None):
                self.salva(f)
                self.precedente=self.c.eventi
            return enable
        except (sqlite3.Error,ValueError):
            self.chiudi()
            return False

    def chiudi(self):
        if self.db is not None:
            self.db.close()
            self.db=None
        self.fase='BLOCCO'

    def arresto(self,uscita_spenta=False):
        if self.db is None:
            return False
        try:
            if uscita_spenta is not True or self.fase=='BLOCCO':
                return False
            self.salva('RAFFREDDAMENTO' if self.c.eventi else 'ATTESA')
            return True
        except (sqlite3.Error,ValueError):
            return False
        finally:
            self.chiudi()
