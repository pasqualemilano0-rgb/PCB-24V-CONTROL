import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.3'))
from ksch import Sch

s=Sch('Termica','LTS LED CONTROL - Interblocco termico esterno J4','0.5','Solo studio da banco - componenti e soglie da convalidare')
s.head=s.head.replace('20250114','20260306').replace('2026-12-27','2027-01-01')
def two(lib,ref,label,x,y,a,b,**kw):
    s.sym(lib,ref,label,x,y,{'1':a,'2':b},**kw)
def port(ref,label,x,y,a,b):
    two('Connector_Generic:Conn_01x02',ref,label,x,y,a,b)
s.text(18,19,'A. Circuito ausiliario isolato dal ramo 24 V. Contatti esterni senza tensione.')
port('J51','12 V DC isolati',35,40,'AUX12','RET')
two('Device:Fuse','F51','DC da definire',88,40,'AUX12','FUSED',rot=90,ref_at=(-5,-6))
port('J52','NC su Q1',140,40,'FUSED','T1')
port('J53','NC su R12',190,40,'T1','T2')
port('J54','Consenso NO',240,40,'T2','PERMIT')
s.text(18,66,'B. Autoritenuta K51 (11-14). Il pulsante di riarmo deve essere rilasciato dopo la pressione.')
two('Switch:SW_Push','SW51','Riarmo NO',45,93,'PERMIT','COIL',ref_at=(-6,-8))
two('Device:D','D51','Ricircolo',95,93,'COIL','RET',rot=270,ref_at=(5,-2))
s.sym('Relay:Relay_DPDT','K51','DPDT 12 V DC',158,93,
      {'A1':'COIL','A2':'RET','11':'PERMIT','12':None,'14':'COIL',
       '21':'J4_1','22':None,'24':'J4_2'},ref_at=(20,-2))
port('J55','Verso J4 V0.4',245,93,'J4_1','J4_2')
s.text(18,126,'C. J55.1 verso J4.1 (T_OUT), J55.2 verso J4.2 (BR). Nessuna massa comune richiesta.')
s.text(18,136,'J52 e J53 aprono a caldo. J54 deve aprire alla perdita del consenso esterno.')
s.text(18,146,'Guasti residui: contatto saldato, riarmo mantenuto, sensore in corto o staccato dal punto caldo.')
s.text(18,156,'F2 termico indipendente sulla V0.4. Lasciare JP1 e JP2 assenti. Nessun uso stradale.')
s.save(sys.argv[1])
