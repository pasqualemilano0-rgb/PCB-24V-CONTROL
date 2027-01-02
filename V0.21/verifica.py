"""Verifica della variante tramite netlist KiCad ed estremi della rete NTC."""
from itertools import product
from pathlib import Path
from math import log
import sys
import xml.etree.ElementTree as ET
from genera import schemi,valori

def leggi(path):
    doc=ET.parse(path)
    componenti={c.get('ref'):c.findtext('value') for c in doc.findall('components/comp')}
    reti={n.get('name'):{(p.get('ref'),p.get('pin')) for p in n} for n in doc.findall('nets/net')}
    return componenti,reti

def verifica(tmp):
    modifiche={}
    for nome in schemi:
        prima,a=leggi(tmp/(nome+'-old.xml'))
        dopo,b=leggi(tmp/(nome+'.xml'))
        assert a==b and prima.keys()==dopo.keys(),nome
        for ref,val in dopo.items():
            if val!=prima[ref]:
                modifiche[ref]=val
    assert modifiche==dict(valori,J62='Serie J5'),modifiche
    print(len(modifiche),'valori o descrizioni modificati, reti invariate')

def soglia(ref,dispersione):
    punti=[]
    for a,b,c,d,e,f,g,h,j in product((-1,1),repeat=9):
        alto=33000*(1+a*.001)
        basso=33000*(1+b*.001)
        r=ref*(1+c*.001)
        v=5*(1+d*.05)
        x=r/(r+(100000 if ref==13700 else 10000)*(1+e*.001))+f*.002/v
        cond=((1-x)/alto+j*dispersione/v)/x-1/basso
        if cond<=0: return None
        punti.append(1/(1/298.15+log(1/cond/(33000*(1+g*.01)))/(3950*(1+h*.01)))-273.15)
    return min(punti),max(punti)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Disattivare -O')
    verifica(Path(sys.argv[1]))
    for na in (0,10,50,100,250,500):
        hot=soglia(13700,na*1e-9)
        cold=soglia(9880,na*1e-9)
        print(na,hot,cold)
        if na==0:
            assert 65<hot[0]<hot[1]<75 and cold[1]<-40
