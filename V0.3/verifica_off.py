"""Verifica topologica del ramo di potenza sulla netlist KiCad XML."""
import sys
import xml.etree.ElementTree as ET
from itertools import product

def check(root):
    parts = {c.get('ref'): c for c in root.findall('components/comp')}
    nets = {n.get('name').lstrip('/'): {p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in root.findall('nets/net')}
    def require(ok, label):
        if not ok:
            raise ValueError(label)
    for jp in ('JP1','JP2'):
        require(parts[jp].find("property[@name='dnp']") is not None, jp+' non DNP')
        require(parts[jp].find('libsource').get('part') == 'Jumper_2_Open', jp)
    require(parts['R4'].find("property[@name='dnp']") is None, 'R4 assente')
    require(nets['FUSED'] == {'F1.2','JP1.1'}, 'FUSED')
    require(nets['ISO_MID'] == {'JP1.2','JP2.1'}, 'ISO_MID')
    require(nets['BR'] == {'JP2.2','Q2.S','R8.1','D2.1'}, 'BR')
    require({'J1.1','R1.1','F1.1'} <= nets['CH_IN'], 'ingresso')
    require({'R1.2','J2.1'} <= nets['LAMP'], 'fanale')
    require({'J1.2','J2.2'} <= nets['GND'], 'ritorno')
    pins = {pin: name for name, nodes in nets.items() for pin in nodes}
    for a,b in product((False,True),repeat=2):
        links = ['F1','R1'] + (['JP1'] if a else []) + (['JP2'] if b else [])
        reached = {pins['J1.1']}
        for _ in links:
            for ref in links:
                pair = {pins[ref+'.1'],pins[ref+'.2']}
                if pair & reached:
                    reached.update(pair)
        require(pins['J2.1'] in reached, 'fanale interrotto')
        require((pins['Q2.S'] in reached) == (a and b), 'ramo inatteso')
        print(int(a),int(b),'fanale connesso, ramo', 'connesso' if a and b else 'aperto')

if __name__ == '__main__':
    check(ET.parse(sys.argv[1]).getroot())
