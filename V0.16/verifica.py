import sys
import xml.etree.ElementTree as ET
from itertools import product
from math import log
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'V0.15'))
from protezione import passo as precedente

def leggi(cartella,nome):
    schema=ET.parse(cartella/(nome+'.xml'))
    p={c.get('ref'):c for c in schema.findall('components/comp')}
    r={n.get('name').lstrip('/'):{x.get('ref')+'.'+x.get('pin') for x in n}
       for n in schema.findall('nets/net')}
    return p,r

def controllo(p,r,t):
    for reti,attese in [(p, {
        'FREE':'U154.2 U154.8','RST_B':'R173.2 U154.13 U161.1',
        'CLK':'J153.1 R165.1 U154.11 U154.3',
        'CLR_N':'R163.2 U152.1 U152.7 U153.1 U153.7 U154.1 U161.7',
        'WAIT':'C161.1 R166.2 R167.1 R169.1','WAIT2':'R169.2 R170.1 U161.2 U161.6',
        'LOW':'R171.2 R172.1 U161.5','DIS':'Q161.D R167.2',
        'OC':'R154.2 R155.1 U152.3 U153.2 U153.6 U161.3',
        'ARM':'J152.4 Q161.G R161.1 R168.1','RUN':'J152.5 Q152.G R158.1 R164.1 U154.5',
        'PRE':'J151.1 R151.1 U151.8','POST':'J151.2 Q151.D',
        'SENSE':'D151.1 Q151.S R151.2 R152.1 U151.1'}),
        (r,{'CONTACT':'J4.2 J5.1','T_OUT':'F2.2 J4.1','BR':'J5.2 Q2.S R8.1 D2.1',
            'CH_IN':'J1.1 F1.1 D1.1 R1.1 U1.8 R18.1','LAMP':'R1.2 J2.1 U1.1',
            'FUSED':'F1.2 JP1.1','ISO_MID':'JP1.2 JP2.1','T_IN':'JP2.2 F2.1'}),
        (t,{'T_OUT':'J62.1 Q61.S R69.1 D61.1','BR':'J62.2 Q61.D'})]:
        for net,pins in attese.items():
            assert reti[net]==set(pins.split()), (net,reti[net])
    assert set('U154.12 U154.4 U154.10 U161.8 R166.1 R171.1 R173.1'.split())<=p['AUX5']
    assert set('Q161.S C161.2 U161.4 R168.2 R170.2 R172.2'.split())<=p['GND']
    assert {'J1.2','J2.2'}<=r['GND']

def percorsi(p,r,t):
    pin={x:(pagina,n) for pagina,reti in enumerate((p,r,t)) for n,nodi in reti.items() for x in nodi}
    fissi=[('J5.1','J62.1'),('J62.2','J151.1'),('J151.2','J5.2'),('R1.1','R1.2'),('R151.1','R151.2')]
    aperti=[(x+'.1',x+'.2') for x in ('F1','JP1','JP2','F2','J4')]+[('Q61.S','Q61.D'),('Q151.S','Q151.D')]
    for stato in product((False,True),repeat=7):
        archi=fissi+[a for a,on in zip(aperti,stato) if on]
        visti={pin['J1.1']}
        for _ in archi:
            for a,b in archi:
                if pin[a] in visti:
                    visti.add(pin[b])
        assert pin['J2.1'] in visti and (pin['Q2.S'] in visti)==all(stato),stato

def passo(stato,clk,arm=True,ok=True,zona=0):
    run,usato,prima=stato
    fronte=clk and not prima
    a=arm and ok and zona==0 and (not usato if fronte else run)
    b=zona!=2 and (fronte or usato)
    return a,b,clk

def logica():
    # 0 sotto LOW, 1 fra LOW e OC, 2 sopra OC.
    s=(False,False,False)
    vecchio=precedente(precedente(precedente((False,False),True),False,oc=True),True)
    assert vecchio[0]
    acceso=passo(s,True)
    assert acceso[0]
    spento=passo(acceso,False,ok=False)
    assert not passo(spento,True)[0]
    assert not passo(passo(acceso,False,arm=False),True)[0]
    assert passo(passo(spento,False,arm=False,zona=2),True)[0]
    assert not passo(passo(s,True,ok=False),True)[0]
    for run,prima,clk,arm,ok,zona in product(*([(False,True)]*5),range(3)):
        a,b,_=passo((run,True,prima),clk,arm,ok,zona)
        assert b==(zona!=2)
        assert not a or (run and arm and ok and zona==0 and not (clk and not prima))
    for _ in range(1000):
        spento=passo(passo(spento,False),True)
        assert not spento[0]

def tempi():
    print('caso,min_ms,max_ms')
    righe=[[],[],[]]
    for k in product((.99,1.01),repeat=6):
        r,a,b,h,l,d=[x*y for x,y in zip(k,(100,200,200,90,10,1))]
        for v,c,eo,el,u,w in product((4.75,5.25),(.95,1.05),(-.005,.005),(-.005,.005),(.999,1.001),(.999,1.001)):
            soglia=(v*10*w/(29*u+10*w)+eo)*(a+b)/b
            blocco=(v*l/(h+l)+el)*(a+b)/b
            req=1/(1/r+1/(a+b))
            fine=v*req/r
            scarica=1/(1/req+1/d)
            minimo=v*scarica/r
            assert minimo<blocco<soglia<fine
            righe[0].append(req*c*log(fine/(fine-soglia)))
            righe[1].append(req*c*log((fine-blocco)/(fine-soglia)))
            righe[2].append(scarica*c*log((fine-minimo)/(blocco-minimo)))
    for nome,dati in zip(('da_zero','da_LOW','attesa_ARM_alto'),righe):
        print(f'{nome},{min(dati):.3f},{max(dati):.3f}')
    assert max(righe[0])<120 and min(righe[1])>30 and max(righe[2])<3

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Disattivare -O')
    cartella=Path(sys.argv[1])
    parti,p=leggi(cartella,'Protezione')
    ramo,r=leggi(cartella,'Ramo')
    _,t=leggi(cartella,'Termica')
    for jp in ('JP1','JP2'):
        assert ramo[jp].find("property[@name='dnp']") is not None
    for ref,val in zip(['R166','R167','R169','R170','R171','R172','C161'],
                       ['100k 1%','1k 1%','200k 1%','200k 1%','90k 1%','10k 1%','1u 5%']):
        assert parti[ref].findtext('value')==val
    controllo(p,r,t)
    percorsi(p,r,t)
    for reti,nome in [(p,'FREE'),(p,'RST_B'),(p,'WAIT2'),(r,'CONTACT'),(r,'BR'),(t,'T_OUT')]:
        prima=reti[nome]
        reti[nome]=prima|{'PONTE.1'}
        try: controllo(p,r,t)
        except AssertionError: pass
        else: raise AssertionError(nome)
        finally: reti[nome]=prima
    logica()
    tempi()
