import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch
s=Sch('Alimentazione','LTS LED CONTROL - Alimentazione posteriore','0.9','Solo banco. Non fabbricare. Nessuna qualifica veicolo.','A3')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-02')
G='GND'
def two(lib,ref,label,x,y,a,b,**kw):
    s.sym(lib,ref,label,x,y,{'1':a,'2':b},**kw)
def port(n,title,x,y,net):
    two('Connector_Generic:Conn_01x02',f'J{n}',title,x,y,net,G)
s.text(16,18,'A. Fine paraurti. Solo derivazioni sui circuiti posteriori esistenti. Numerazione interna di studio.')
lines=['IND_SX','IND_DX','POS_SX','POS_DX','STOP','RETRO','NEBBIA']
mapping={str(i+1):net for i,net in enumerate(lines+[G])}
for ref,x,title in [('J91',53,'Dal cablaggio'),('J92',355,'Ai fanali')]:
    s.sym('Connector_Generic:Conn_01x08',ref,title,x,79,mapping,ref_at=(5,-13))
for i,net in enumerate(lines):
    y=34+17*i
    a,b='F_'+net,'D_'+net
    two('Device:Fuse',f'F{91+i}','DNP',118,y,net,a,rot=90,ref_at=(-4,-6),dnp=True)
    two('Device:D',f'D{91+i}','HV',191,y,b,a,rot=180,ref_at=(-4,-6))
    two('Device:D',f'D{101+i}','HV',266,y,'BUS',b,rot=180,ref_at=(-4,-6))
s.text(16,151,'B. Prelievi disabilitati con F91-F97 assenti. Nessuna riserva di energia dimensionata. Nessun positivo fisso.')
two('Device:D_Zener','D82','SMCJ33A uni',37,173,'BUS',G,rot=270,ref_at=(5,-3))
for i,(x,y,rail,val) in enumerate([(83,173,'BUS','10u 100V'),(125,173,'BUS','100n 100V'),(224,173,'AUX5','4u7 16V'),(265,173,'AUX5','1u 16V'),(368,173,'3V3','4u7 10V')]):
    two('Device:C',f'C{81+i}',val,x,y,rail,G)
s.sym('Converter_DCDC:R-78HB5.0-0.5','U81','R-78HB5.0-0.5',175,173,{'1':'BUS','2':G,'3':'AUX5'},ref_at=(-10,-10))
s.sym('Regulator_Linear:MCP1703Ax-330xxDB','U82','MCP1703A 3V3 DB',315,173,{'1':'AUX5','2':G,'3':'3V3'},ref_at=(-10,-10))
port(82,'5 V verso J61',45,218,'AUX5')
port(83,'3V3 verso J3.1/2',128,218,'3V3')
for i,name in enumerate(('BUS',G)):
    s.sym('power:PWR_FLAG',f'#FLG08{i}', 'PWR_FLAG',195+43*i,218,{'1':name})
s.text(16,248,'Studio alimentazione separato dalla misura. Non mettere il passante in parallelo allo shunt.')
s.text(16,260,'Con tutte le luci spente il bus decade. Compensazione vietata. Non collegare al veicolo.')
s.save(sys.argv[1])
