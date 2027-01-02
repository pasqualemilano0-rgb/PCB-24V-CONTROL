import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch
s=Sch('Contatto','LTS LED CONTROL - Interblocco J4','0.17','Solo simulazione. Non montare.','A4')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-02')
def port(n,x,y,*nets):
    s.sym(f'Connector_Generic:Conn_01x{len(nets):02}',f'J{n}','Interno',x,y,{str(i+1):net for i,net in enumerate(nets)})
def r(n,x,y,v,a,b):
    s.sym('Device:R',f'R{n}',v,x,y,{'1':a,'2':b})
g='GND'
s.text(14,17,'A. J171 verso J4. Solo contatto NO di potenza. K171 simbolo funzionale, guida forzata obbligatoria.')
port(171,35,49,'IN_J4','OUT_J4')
s.sym('Relay:Relay_DPDT','K171','NO+NC guidati (studio)',100,50,{'11':'IN_J4','12':None,'14':'OUT_J4','21':'LOOP','22':g,'24':None,'A1':'VCOIL','A2':'SW'},ref_at=(16,-13))
s.sym('Device:D','D171','Ricircolo',183,49,{'1':'VCOIL','2':'SW'},rot=270)
port(172,243,50,'VCOIL',g)
s.text(14,82,'B. Consenso indipendente WD_OK e richiesta REQ. Alimentazione bobina regolata da qualificare.')
for i,(cmd,d,src) in enumerate([('REQ','SW','MID'),('WD_OK','MID',g)]):
    x=33+120*i
    r(171+i*2,x,111,'1k',cmd,'G'+str(i))
    r(172+i*2,x+35,111,'47k','G'+str(i),g)
    s.sym('Device:Q_NMOS','Q'+str(171+i),'N logic',x+76,111,{'G':'G'+str(i),'D':d,'S':src})
s.text(14,141,'C. Riscontro NC. R176 e R177 accanto a K171. ADC riferito a VREF. Solo studio.')
port(173,38,168,'VREF',g,'REQ','WD_OK','FB')
r(175,106,168,'1k 1%','VREF','FB')
r(176,164,168,'330R 1%','FB','LOOP')
r(177,223,168,'1k 1%','LOOP',g)
s.save(sys.argv[1])
