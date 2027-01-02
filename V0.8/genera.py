import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch
s=Sch('Alimentazione','LTS LED CONTROL - Alimentazione ausiliaria','0.8','Solo banco. Non fabbricare. Nessuna qualifica veicolo.')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-02')
G='GND'
def two(lib,ref,label,x,y,a,b,**kw):
    s.sym(lib,ref,label,x,y,{'1':a,'2':b},**kw)
def port(n,title,x,y,net):
    two('Connector_Generic:Conn_01x02',f'J{n}',title,x,y,net,G)
s.text(16,18,'A. Linea ausiliaria separata. Non alimentare da CH_IN, LAMP, CAN o EBS.')
port(81,'AUX 24 V',34,40,'AUX24')
two('Device:Fuse','F81','DC da definire',81,40,'AUX24','FUSED',rot=90,ref_at=(-6,-7))
two('Device:D','D81','Serie HV',129,40,'VIN','FUSED',rot=180,ref_at=(-6,-7))
two('Device:D_Zener','D82','SMCJ33A uni',171,40,'VIN',G,rot=270,ref_at=(5,-3))
for i,(x,y,rail,val) in enumerate([(215,40,'VIN','10u 100V'),(255,40,'VIN','100n 100V'),(98,92,'AUX5','4u7 16V'),(143,92,'AUX5','1u 16V'),(248,92,'3V3','4u7 10V')]):
    two('Device:C',f'C{81+i}',val,x,y,rail,G)
s.text(16,69,'B. Conversione 5 V e regolatore 3,3 V. Limiti di carico da verificare a caldo.')
s.sym('Converter_DCDC:R-78HB5.0-0.5','U81','R-78HB5.0-0.5',45,92,{'1':'VIN','2':G,'3':'AUX5'},ref_at=(-10,-10))
s.sym('Regulator_Linear:MCP1703Ax-330xxDB','U82','MCP1703A 3V3 DB',195,92,{'1':'AUX5','2':G,'3':'3V3'},ref_at=(-10,-10))
s.text(16,124,'C. Uscite di alimentazione. Massa comune. Non collegare sorgenti in parallelo.')
port(82,'5 V verso J61',44,142,'AUX5')
port(83,'3V3 verso J3.1/2',115,142,'3V3')
for i,name in enumerate(('VIN',G)):
    s.sym('power:PWR_FLAG',f'#FLG08{i}', 'PWR_FLAG',183+43*i,142,{'1':name})
s.text(16,163,'JP1 e JP2 assenti. TVS per impulsi limitati. Load dump non validato.')
s.save(sys.argv[1])
