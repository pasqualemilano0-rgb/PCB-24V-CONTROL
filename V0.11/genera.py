import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch
s=Sch('Termica','LTS LED CONTROL - Protezione elettronica J4','0.11','Solo studio da banco. JP1 e JP2 assenti. Non fabbricare.','A3')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-02')
V,G='AUX5','GND'
def two(lib,ref,label,x,y,a,b,**kw):
    s.sym(lib,ref,label,x,y,{'1':a,'2':b},**kw)
def r(n,v,x,y,a,b):
    two('Device:R','R'+str(n),v,x,y,a,b)
def port(n,title,x,y,*nets):
    s.sym(f'Connector_Generic:Conn_01x{len(nets):02}',f'J{n}',title,x,y,{str(i+1):net for i,net in enumerate(nets)})
s.text(18,18,'A. Alimentazione regolata di banco e soglie comuni. GND in comune con V0.4. Ingressi ADC ad alta impedenza.')
port(61,'5 V regolati',40,39,V,G)
r(61,'10k 0.1%',85,39,V,'HOT')
r(62,'1.37k 0.1%',125,39,'HOT',G)
r(63,'10k 0.1%',165,39,V,'OPEN')
r(64,'9.88k 0.1%',205,39,'OPEN',G)
for i,x in enumerate((250,290,330)):
    two('Device:C',f'C{61+i}',('100nF','100nF','1uF')[i],x,39,V,G)
for i,name in enumerate((V,G)):
    s.sym('power:PWR_FLAG',f'#FLG0{i+1}','PWR_FLAG',365+22*i,39,{'1':name})
for i,(y,n,part) in enumerate(((95,'TQ','Q1'),(150,'TR','R12'))):
    u='U'+str(61+i)
    s.text(18,y-23,f'Sensore su {part}. NTC 10k B3950 di studio. Uscite a collettore aperto sulla rete TEMP_OK.')
    r(65+2*i,'10k 0.1%',40,y,V,n)
    r(66+2*i,'10k 0.1%',82,y,n,G)
    two('Device:Thermistor_NTC',f'RT{61+i}','10k B3950',127,y,n,G)
    for unit,x,pins in [(1,180,{'1':'TEMP_OK','2':'HOT','3':n}),(2,230,{'7':'TEMP_OK','5':'OPEN','6':n}),(3,263,{'4':G,'8':V})]:
        s.sym('Comparator:LM2903',u,'LM2903B-Q1',x,y,pins,unit=unit,ref_at=(5,-9))
s.text(18,184,'B. J62.1 verso J4.1 (T_OUT), J62.2 verso J4.2 (BR). Sgancio del solo ramo di compensazione.')
port(62,'J4 V0.4',40,210,'T_OUT','BR')
s.sym('Device:Q_PMOS','Q61','P 100V studio',90,210,{'S':'T_OUT','G':'GATE','D':'BR'})
r(69,'10k',145,210,'T_OUT','GATE')
two('Device:D_Zener','D61','12V studio',182,210,'T_OUT','GATE',rot=270)
r(70,'10k',225,210,'GATE','DRV')
for ref,x,d,g,src in [('Q62',270,'DRV','TEMP_OK','MID'),('Q63',340,'MID','ENABLE','LOCK_S')]:
    s.sym('Device:Q_NMOS',ref,'N 100V logic',x,210,{'D':d,'G':g,'S':src})
r(71,'10k',40,252,V,'TEMP_OK')
r(72,'100k',83,252,'TEMP_OK',G)
r(73,'47k',126,252,'ENABLE',G)
r(74,'1k',165,252,'CMD','ENABLE')
port(63,'Supervisore',215,250,'CMD',G,'TEMP_OK','TQ','TR')
s.sym('Device:Q_NMOS','Q71','N logic',266,250,{'D':'LOCK_S','G':'ARMED','S':G})
s.sym('74xx:74HC74','U71','SN74HC74-Q1',307,94,{'1':'TEMP_OK','2':V,'3':'ENABLE','4':V,'5':'ARMED','6':None},unit=1,ref_at=(7,-12))
s.sym('74xx:74HC74','U71','SN74HC74-Q1',307,149,{'8':None,'9':None,'10':V,'11':G,'12':G,'13':V},unit=2,ref_at=(7,-12))
s.sym('74xx:74HC74','U71','SN74HC74-Q1',375,96,{'7':G,'14':V},unit=3,ref_at=(5,-4))
two('Device:C','C71','100nF',377,150,V,G)
r(75,'100k',370,210,'ARMED',G)
port(71,'RESET OD',302,234,'TEMP_OK',G)
s.text(18,277,'U72/U73: reset 5 V e 3V3. J71 solo open drain. CMD a zero prima del nuovo fronte. Solo banco.')
for ref,model,x,y,sense in [('U72','G50',350,235,V),('U73','G33',360,60,'MON3V3')]:
    s.sym('Power_Supervisor:TPS3808DBV',ref,'TPS3808'+model+'-Q1',x,y,
          {'1':'RST_'+ref,'2':G,'3':V,'4':None,'5':sense,'6':V},ref_at=(6,-8))
two('Device:C','C72','100nF',390,233,V,G)
port(72,'Sense 3V3 J83',220,62,'MON3V3',G)
two('Device:C','C73','100nF',302,62,V,G)
r(76,'100k',264,62,'MON3V3',G)
r(77,'100R',146,62,'RST_U72','TEMP_OK')
r(78,'100R',90,62,'RST_U73','TEMP_OK')
s.save(sys.argv[1])
