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
lines=['IND_SX','IND_DX','POS_SX','POS_DX','STOP','RETRO','NEBBIA']
root=ET.parse(sys.argv[1])
expected={
 'BUS':{'U81.1','D82.1','C81.1','C82.1'},
 'AUX5':set('U81.3 U82.1 C83.1 C84.1 J82.1'.split()),
 '3V3':set('U82.3 C85.1 J83.1'.split()),
 'GND':set('J91.8 J92.8 J82.2 J83.2 C81.2 C82.2 C83.2 C84.2 C85.2 D82.2 U81.2 U82.2'.split())}
for i,line in enumerate(lines):
    f,a,b=f'F{91+i}',f'D{91+i}',f'D{101+i}'
    require(root.find(f".//comp[@ref='{f}']/property[@name='dnp']") is not None,f)
    expected[line]={f'J91.{i+1}',f'J92.{i+1}',f+'.1'}
    expected['F_'+line]={f+'.2',a+'.2'}
    expected['D_'+line]={a+'.1',b+'.2'}
    expected['BUS'].add(b+'.1')
require(psu==expected,'topologia')
for board,port,rail in [(term,'J61','AUX5'),(comp,'J3','3V3')]:
    require(port+'.1' in board[rail] and port+'.2' in board['GND'],port)
pins={pin:n for n,group in psu.items() for pin in group}
diodes=[f'D{i}' for i in [*range(91,98),*range(101,108)]]
count=0
for short in [None]+diodes:
    links=[(pins[d+'.2'],pins[d+'.1']) for d in diodes]
    if short:
        links.append((pins[short+'.1'],pins[short+'.2']))
    for enabled in (False,True):
        edges=links.copy()
        if enabled:
            for i in range(91,98):
                a,b=pins[f'F{i}.1'],pins[f'F{i}.2']
                edges.extend([(a,b),(b,a)])
        for mask in range(128):
            active={n for i,n in enumerate(lines) if mask & (1<<i)}
            reach=active.copy()
            while True:
                more={b for a,b in edges if a in reach}-reach
                if not more:
                    break
                reach.update(more)
            require(reach.intersection(lines)==active,'ritorno')
            require(('BUS' in reach)==(enabled and bool(active)),'bus')
            count+=1
print(count,'stati ideali, nessun ritorno tra linee')
print('V ingresso, W uscita, mA ingresso, ms autonomia, uF ideali per 500 ms')
for vin,p in product((18,24,28,32),(.3,1.25)):
    bus=vin-2
    energy=.5*(bus**2-9**2)*.8
    print(vin,p,round(1000*p/(bus*.8),2),round(1000*10.1e-6*energy/p,2),round(500000*p/energy))
