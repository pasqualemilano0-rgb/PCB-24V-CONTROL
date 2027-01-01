import sys
import xml.etree.ElementTree as ET
from itertools import product

def require(test, msg):
    if not test:
        raise ValueError(msg)

def check(root):
    parts = {c.get('ref'): c for c in root.findall('components/comp')}
    nets = {n.get('name').lstrip('/'): {p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in root.findall('nets/net')}
    for jp in ('JP1','JP2'):
        require(parts[jp].find("property[@name='dnp']") is not None, jp)
        require(parts[jp].find('libsource').get('part') == 'Jumper_2_Open', jp)
    for net, expected in {
        'FUSED':'F1.2 JP1.1','ISO_MID':'JP1.2 JP2.1','T_IN':'JP2.2 F2.1',
        'T_OUT':'F2.2 J4.1','BR':'J4.2 Q2.S R8.1 D2.1',
        'I_CMP':'R24.2 R25.1 U2.3 U2.6','I_LAMP':'R2.2 C1.1 J3.5 R24.1',
        'TH_LO':'R3.2 R4.1 U2.2','TH_HI':'R5.2 R6.1 U2.5',
        'CH_IN':'J1.1 F1.1 D1.1 R1.1 U1.8 R18.1','LAMP':'R1.2 J2.1 U1.1'
    }.items():
        require(nets[net] == set(expected.split()), net)
    require({'J1.2','J2.2','R25.2','R4.2','R6.2'} <= nets['GND'], 'GND')
    require({'R3.1','R5.1'} <= nets['3V3'], '3V3')
    pins = {pin:name for name,nodes in nets.items() for pin in nodes}
    for state in product((False,True),repeat=5):
        links = ['R1']+[r for r,on in zip(('F1','JP1','JP2','F2','J4'),state) if on]
        reached = {pins['J1.1']}
        for _ in links:
            for ref in links:
                pair = {pins[ref+'.1'],pins[ref+'.2']}
                if pair & reached:
                    reached.update(pair)
        require(pins['J2.1'] in reached and (pins['Q2.S'] in reached)==all(state), state)
    print('32 stati del percorso di potenza verificati')
    refs = ['R2','R24','R25','R3','R4','R5','R6']
    values = []
    for r in refs:
        v = parts[r].findtext('value')
        require(v.endswith('k 1%') and parts[r].find("property[@name='dnp']") is None,r)
        values.append(float(v.split('k')[0]))
    lo,hi,margin = [],[],[]
    for scale in product((.99,1.01),repeat=8):
        a,b,c,d,e,f,g = [v*k for v,k in zip(values,scale)]
        gain = 2.5*scale[7]*c/(a+b+c)
        for rail in (3.135,3.465):
            low,high = rail*e/(d+e),rail*g/(f+g)
            lo.append(low/gain)
            hi.append(high/gain)
            margin.append(rail-2-max(rail*c/(a+b+c),low,high))
    require(min(margin)>0 and .2<min(lo)<=max(lo)<.3<min(hi)<=max(hi)<.6,'finestra')
    print('512 casi statici, soglie A',min(lo),max(lo),min(hi),max(hi),'margine V',min(margin))

if __name__ == '__main__':
    check(ET.parse(sys.argv[1]).getroot())
