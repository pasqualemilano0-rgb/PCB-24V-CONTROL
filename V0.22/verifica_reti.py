import xml.etree.ElementTree as ET

def leggi(path):
    doc=ET.parse(path)
    componenti={c.get('ref'):c.findtext('value') for c in doc.findall('components/comp')}
    reti={n.get('name').lstrip('/'):{p.get('ref')+'.'+p.get('pin') for p in n} for n in doc.findall('nets/net')}
    return componenti,reti

def controlla(out):
    old,a=leggi(out/'precedente.xml')
    new,b=leggi(out/'Protezione.xml')
    assert a==b and old.keys()==new.keys()
    assert {k:v for k,v in new.items() if old[k]!=v}=={
        'R163':'47k 1%','R173':'47k 1%','U154':'SN74HCS74-Q1'}
    path=out/'Alimentazione.xml'
    c,n=leggi(path)
    for k,v in {'U82':'TPS62162-Q1','C84':'10u 16V X7R','C85':'22u 10V X7R',
                'C86':'22u 10V X7R','L221':'3u3 1.5A studio'}.items(): assert c[k]==v
    for nome,pins in {'3V3':'C85.1 C86.1 J83.1 L221.2 U82.6',
        'AUX5':'C83.1 C84.1 J82.1 U81.3 U82.2 U82.3','SW':'L221.1 U82.7',
        'GND':'C81.2 C82.2 C83.2 C84.2 C85.2 C86.2 D82.2 J82.2 J83.2 J91.8 J92.8 U81.2 U82.1 U82.4 U82.5 U82.9'}.items():
        assert n[nome]==set(pins.split()),nome
    assert any(p=={'U82.8'} and k.startswith('unconnected') for k,p in n.items())
    doc=ET.parse(path)
    for i in range(1,8):
        assert doc.find(f"components/comp[@ref='F{90+i}']/property[@name='dnp']") is not None
        assert {f'J91.{i}',f'J92.{i}',f'F{90+i}.1'} in n.values()
