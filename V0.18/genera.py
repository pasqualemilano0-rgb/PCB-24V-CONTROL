import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch
s=Sch('Fotovoltaico','LTS LED CONTROL - J4 a basso consumo','0.18','Solo simulazione. Non montare.','A3')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-02')
def port(n,x,y,title,*nets):
    s.sym(f'Connector_Generic:Conn_01x{len(nets):02}',f'J{n}',title,x,y,{str(i+1):net for i,net in enumerate(nets)})
def r(n,x,y,v,a,b):
    s.sym('Device:R',f'R{n}',v,x,y,{'1':a,'2':b})
def mos(n,x,y,v,gate,d,source):
    s.sym('Device:Q_NMOS',f'Q{n}',v,x,y,{'G':gate,'D':d,'S':source})
g='GND'
s.text(16,18,'A. V0.18 - Interfaccia interna J182 per driver fotovoltaico esterno allo schema. 1 anodo, 2 catodo, 3 PV-, 4 PV+.')
port(181,40,52,'Supervisore','3V3',g,'REQ','WD_OK','ADC_A','ADC_B')
r(181,102,52,'180R 1%','3V3','LED_A')
port(182,170,52,'VOMDA1271 studio','LED_A','LED_K','SRC','GATE')
r(182,240,52,'10M','GATE','SRC')
mos(181,296,52,'N HV studio','GATE','A','SRC')
mos(182,354,52,'N HV studio','GATE','B','SRC')
port(183,397,52,'J4','A','B')
s.text(16,95,'B. Comando LED da REQ e watchdog esterno. Massa comune solo sul lato logico e sui partitori di diagnosi.')
for i,(cmd,d,src) in enumerate([('REQ','LED_K','MID'),('WD_OK','MID',g)]):
    x=33+175*i
    r(183+i*2,x,125,'1k',cmd,'G'+str(i))
    r(184+i*2,x+51,125,'47k','G'+str(i),g)
    mos(183+i,x+112,125,'N logic','G'+str(i),d,src)
s.text(16,163,'C. Misure diagnostiche ai lati di J4. Nessuna equivalenza con un contatto NC guidato. Ingressi ADC da proteggere.')
for i,a in enumerate(('A','B')):
    y=190+42*i
    r(187+3*i,48,y,'100k 1%',a,'DIV_'+a)
    r(188+3*i,112,y,'100k 1%','DIV_'+a,'ADC_'+a)
    r(189+3*i,184,y,'10k 1%','ADC_'+a,g)
    s.sym('Device:C',f'C{181+i}','1n',254,y,{'1':'ADC_'+a,'2':g})
r(193,335,232,'47k 1%','B',g)
s.text(16,264,'JP1, JP2, F91-F97 assenti. J4 aperto. Nessuna prova sul veicolo.')
s.save(sys.argv[1])
