from itertools import product
from math import log
import sys
import xml.etree.ElementTree as ET

def limiti():
    oc, tempi = [], []
    for v,a,b,e in product((4.75,5.25),(.999,1.001),(.999,1.001),(-.005,.005)):
        for sh,g in product((.99,1.01),(.998,1.002)):
            oc.append((v*10*b/(29*a+10*b)+e)/(sh*g))
        ref = v*10*b/(15*a+10*b)+e
        for r,c,start,out in product((.999,1.001),(.95,1.05),(0,.1),(.97*v,v)):
            tempi.append(49.9*r*c*log((out-start)/(out-ref)))
    return min(oc),max(oc),min(tempi),max(tempi)

def verifica(reti):
    for nome,pins in {
        'PRE':'J151.1 R151.1 U151.8','SENSE':'D151.1 Q151.S R151.2 R152.1 U151.1',
        'POST':'J151.2 Q151.D','PG':'D151.2 Q151.G R152.2 R153.1','DRV':'Q152.D R153.2',
        'IMON':'J152.6 U151.5 U152.2','OC':'R154.2 R155.1 U152.3 U153.2 U153.6',
        'REF':'R156.2 R157.1 U152.5','T':'C151.1 R158.2 U152.6',
        'RUN':'J152.5 Q152.G R158.1 R164.1 U154.5','CLK':'J153.1 R165.1 U154.3',
        'CLR_N':'R163.2 U152.1 U152.7 U153.1 U153.7 U154.1',
        'ARM':'J152.4 R161.1','PERMIT':'J152.3 R159.1',
        'ARM_DIV':'R161.2 R162.1 U153.5','PERMIT_DIV':'R159.2 R160.1 U153.3',
        'AUX5':'C152.1 C153.1 C154.1 C155.1 J152.1 R154.1 R156.1 R163.1 U151.6 U152.8 U153.8 U154.10 U154.13 U154.14 U154.2 U154.4',
        'GND':'C151.2 C152.2 C153.2 C154.2 C155.2 J152.2 J153.2 Q152.S R155.2 R157.2 R160.2 R162.2 R164.2 R165.2 U151.2 U151.3 U151.4 U151.7 U152.4 U153.4 U154.11 U154.12 U154.7'
    }.items():
        if reti[nome]!=set(pins.split()):
            raise ValueError(nome)

def passo(stato,clk,arm=True,permit=True,oc=False,timeout=False):
    run,prima=stato
    return (arm and permit and not oc and not timeout and (run or (clk and not prima)),clk)

def test(path):
    reti={n.get('name').lstrip('/'):{p.get('ref')+'.'+p.get('pin') for p in n}
          for n in ET.parse(path).findall('nets/net')}
    verifica(reti)
    for nome in ('POST','CLR_N','T','ARM_DIV','IMON'):
        try:
            verifica(dict(reti,**{nome:set()}))
        except ValueError:
            continue
        raise AssertionError(nome)
    acceso=passo((False,False),True)
    assert acceso[0]
    for guasto in (dict(arm=False),dict(permit=False),dict(oc=True),dict(timeout=True)):
        spento=passo(acceso,True,**guasto)
        assert not spento[0] and not passo(spento,True)[0]
        assert not passo((False,False),True,**guasto)[0]
        assert passo(passo(spento,False),True)[0]

fusibili=[(.5,.3046,.0824),(.63,.2022,.1381),(.75,.1444,.2143),(1,.078,.6029)]
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Usare Python senza -O')
    test(sys.argv[1])
    lo,hi,tmin,tmax=limiti()
    print(limiti(),file=sys.stderr)
    assert lo>1.161 and 20<tmin<tmax<29.5
    print('F1_A,V,Imin_A,Imax_A,OC,limite_ipotetico_ms,R12_J_max,I2t_impulso_percento,almeno_2x')
    for (f,rf,i2t),v in product(fusibili,(18,24,28,32)):
        correnti=[(v/(r+.22+sh+rf),r) for r,sh in product((14.25,15.75),(.0495,.0505))]
        minimo=min(i for i,r in correnti)
        massimo=max(i for i,r in correnti)
        oc='si' if minimo>hi else 'no' if massimo<lo else 'incerto'
        ms=.5 if oc=='si' else tmax+.5
        energia=max(i*i*r for i,r in correnti)*ms/1000
        assert (v!=18 or minimo<lo) and (v!=32 or oc=='si')
        print(f'{f},{v},{minimo:.4f},{massimo:.4f},{oc},{ms:.3f},{energia:.4f},{100*.020*1.161**2/i2t:.2f},{int(minimo>=2*f)}')
