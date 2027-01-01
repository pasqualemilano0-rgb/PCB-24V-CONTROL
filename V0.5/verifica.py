import sys
import xml.etree.ElementTree as ET
from itertools import product

def nets(path):
    return {n.get('name').lstrip('/'): {p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in ET.parse(path).findall('nets/net')}

def require(ok, label):
    if not ok:
        raise ValueError(label)

board, power = map(nets,sys.argv[1:])
for name,pins in {
    'AUX12':'J51.1 F51.1','FUSED':'F51.2 J52.1','T1':'J52.2 J53.1',
    'T2':'J53.2 J54.1','PERMIT':'J54.2 K51.11 SW51.1',
    'COIL':'SW51.2 K51.14 K51.A1 D51.1','RET':'K51.A2 D51.2 J51.2',
    'J4_1':'J55.1 K51.21','J4_2':'J55.2 K51.24'
}.items():
    require(board[name]==set(pins.split()),name)
require(power['T_OUT']=={'F2.2','J4.1'} and power['BR']=={'J4.2','R8.1','D2.1','Q2.S'},'J4')
wire={pin:net for net,group in board.items() for pin in group}

def coil(aux,fuse,t1,t2,permit,reset,previous):
    links=[('K51.11','K51.14')] if previous else []
    for ref,closed in zip(('F51','J52','J53','J54','SW51'),(fuse,t1,t2,permit,reset)):
        if closed:
            links.append((ref+'.1',ref+'.2'))
    live={wire['J51.1']} if aux else set()
    for _ in links:
        for a,b in links:
            pair={wire[a],wire[b]}
            if live & pair:
                live.update(pair)
    return wire['K51.A1'] in live and wire['K51.A2']==wire['J51.2']

for bits in product((False,True),repeat=7):
    require(coil(*bits)==(all(bits[:5]) and any(bits[5:])),bits)
for index in range(5):
    run=[True]*5
    k=coil(*run,True,False)
    require(k and coil(*run,False,k),'ritenuta')
    run[index]=False
    k=coil(*run,False,k)
    require(not k,'mancato sgancio')
    run[index]=True
    require(not coil(*run,False,k),'ripartenza')
    require(coil(*run,True,k),'riarmo mantenuto non rilevato')
print('128 stati ideali e 5 sequenze di interruzione e ripristino superati')
print('Limite confermato: riarmo mantenuto permette la ripartenza')
