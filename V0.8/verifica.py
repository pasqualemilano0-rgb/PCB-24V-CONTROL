import sys
import xml.etree.ElementTree as ET
from itertools import product

def nets(file):
    return {n.get('name').lstrip('/'): {p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in ET.parse(file).findall('nets/net')}

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

psu,term,comp=map(nets,sys.argv[1:])
expected={
 'AUX24':'J81.1 F81.1','FUSED':'F81.2 D81.2',
 'VIN':'D81.1 D82.1 U81.1 C81.1 C82.1',
 'AUX5':'U81.3 U82.1 C83.1 C84.1 J82.1',
 '3V3':'U82.3 C85.1 J83.1',
 'GND':'J81.2 J82.2 J83.2 C81.2 C82.2 C83.2 C84.2 C85.2 D82.2 U81.2 U82.2'}
require(set(psu)==set(expected),'rete inattesa')
for name,pins in expected.items():
    require(psu[name]==set(pins.split()),name)
for board,port,rail in [(term,'J61','AUX5'),(comp,'J3','3V3')]:
    require(port+'.1' in board[rail] and port+'.2' in board['GND'],port)
print('6 reti, polarità D81/D82 e 2 interfacce OK')
print('Vin_V I5_mA I33_mA Iingresso_mA P_LDO_W')
for vin,i5,i33 in product((18,24,28,32),(.03,.15),(.03,.10)):
    effective=vin-1
    total=i5+i33
    require(9<=effective<=72 and total<=.5 and i33<=.25,'campo nominale')
    print(vin,round(i5*1000),round(i33*1000),round(5000*total/(.8*effective),2),round(1.7*i33,3))
