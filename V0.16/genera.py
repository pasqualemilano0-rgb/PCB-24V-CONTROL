import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch
s=Sch('Protezione','LTS LED CONTROL - Guardia impulso di banco','0.16','Solo studio da banco. JP1 e JP2 assenti. Non fabbricare.','A2')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-02')
V,G='AUX5','GND'
def two(lib,ref,label,x,y,a,b,**kw):
    s.sym(lib,ref,label,x,y,{'1':a,'2':b},**kw)
def r(n,v,x,y,a,b):
    two('Device:R','R'+str(n),v,x,y,a,b)
def port(n,title,x,y,*nets):
    s.sym(f'Connector_Generic:Conn_01x{len(nets):02}',f'J{n}',title,x,y,{str(i+1):net for i,net in enumerate(nets)})
s.text(16,18,'A. Solo ramo compensazione. J151.1 da J62.2, J151.2 a J5.2. Non toccare il percorso del fanale.')
port(151,'Ramo',35,42,'PRE','POST')
r(151,'50m 1%',82,42,'PRE','SENSE')
s.sym('Amplifier_Current:INA240A1D','U151','INA240A1-Q1',145,42,{'1':'SENSE','2':G,'3':G,'4':G,'5':'IMON','6':V,'7':G,'8':'PRE'},ref_at=(5,-10))
s.sym('Device:Q_PMOS','Q151','P HV studio',207,42,{'S':'SENSE','D':'POST','G':'PG'})
r(152,'10k',252,42,'SENSE','PG')
two('Device:D_Zener','D151','12V studio',287,42,'SENSE','PG',rot=270)
r(153,'10k',327,42,'PG','DRV')
s.sym('Device:Q_NMOS','Q152','N HV logic',375,42,{'G':'RUN','D':'DRV','S':G})
s.text(16,72,'B. Soglia di corrente e finestra RC attivata dal fronte di CLK. Uscite open collector.')
for i,(a,b,v) in enumerate([ (V,'OC','29k'),('OC',G,'10k'),(V,'REF','15k'),('REF',G,'10k'),('RUN','T','49.9k')]):
    r(154+i,v+' 0.1%',31+i*40,96,a,b)
two('Device:C','C151','1u 5%',232,96,'T',G)
def comp(ref,y,a,b,c,d):
    for unit,x,pins in [(1,279,{'1':'CLR_N','2':b,'3':a}),(2,331,{'7':'CLR_N','5':c,'6':d}),(3,377,{'4':G,'8':V})]:
        s.sym('Comparator:LM2903',ref,'LM2903B-Q1',x,y,pins,unit=unit,ref_at=(3,-10))
comp('U152',96,'OC','IMON','REF','T')
s.text(16,128,'C. PERMIT da TEMP_OK e ARM da impulso logico 5 V. Il livello basso su ARM revoca il consenso.')
port(152,'Controllo',38,153,V,G,'PERMIT','ARM','RUN','IMON')
for i,name in enumerate(('PERMIT','ARM')):
    r(159+i*2,'330k',95+85*i,153,name,name+'_DIV')
    r(160+i*2,'220k',135+85*i,153,name+'_DIV',G)
comp('U153',153,'PERMIT_DIV','OC','ARM_DIV','OC')
s.text(16,186,'D. Memoria dello sgancio. Un fronte per finestra ARM. Solo simulazione, non fabbricare.')
r(163,'10k',34,214,V,'CLR_N')
r(164,'100k',70,214,'RUN',G)
for unit,x,pins in [(1,122,{'1':'CLR_N','2':'FREE','3':'CLK','4':V,'5':'RUN','6':None}),(2,186,{'8':'FREE','9':None,'10':V,'11':'CLK','12':V,'13':'RST_B'}),(3,246,{'7':G,'14':V})]:
    s.sym('74xx:74HC74','U154','SN74HC74-Q1',x,214,pins,unit=unit,ref_at=(7,-12))
port(153,'Trigger',312,214,'CLK',G)
r(165,'47k',367,214,'CLK',G)
for i in range(4):
    two('Device:C',f'C{152+i}','100n',35+42*i,254,V,G)
for i,n in enumerate((V,G)):
    s.sym('power:PWR_FLAG',f'#FLG0{i+1}','PWR_FLAG',210+40*i,254,{'1':n})
s.text(16,282,'E. Riarmo solo dopo pausa ARM. WAIT2 alto azzera B. WAIT2 sopra LOW tiene A in reset.')
r(166,'100k 1%',32,307,V,'WAIT')
two('Device:C','C161','1u 5%',74,307,'WAIT',G)
r(167,'1k 1%',113,307,'WAIT','DIS')
s.sym('Device:Q_NMOS','Q161','N logic',161,307,{'G':'ARM','D':'DIS','S':G})
r(168,'100k',210,307,'ARM',G)
r(169,'200k 1%',257,307,'WAIT','WAIT2')
r(170,'200k 1%',304,307,'WAIT2',G)
r(171,'90k 1%',350,307,V,'LOW')
r(172,'10k 1%',397,307,'LOW',G)
r(173,'10k',32,357,V,'RST_B')
two('Device:C','C162','100n',78,357,V,G)
for unit,x,pins in [(1,140,{'1':'RST_B','2':'WAIT2','3':'OC'}),(2,213,{'7':'CLR_N','5':'LOW','6':'WAIT2'}),(3,290,{'4':G,'8':V})]:
    s.sym('Comparator:LM2903','U161','LM2903B-Q1',x,357,pins,unit=unit,ref_at=(3,-10))
s.save(sys.argv[1])
