import sys,math
from itertools import product
import xml.etree.ElementTree as ET

def require(test,msg):
    if not test:
        raise ValueError(msg)

def nets(root):
    return {n.get('name').lstrip('/'): {p.get('ref')+'.'+p.get('pin') for p in n.findall('node')}
            for n in root.findall('nets/net')}

root=ET.parse(sys.argv[1])
board=nets(root)
power=nets(ET.parse(sys.argv[2]))
require(power['T_OUT']=={'F2.2','J4.1'} and power['BR']=={'J4.2','R8.1','D2.1','Q2.S'},'J4')
for name,pins in {
'AUX5':'C61.1 C62.1 C63.1 C71.1 C72.1 C73.1 U72.3 U72.5 U72.6 U73.3 U73.6 J61.1 R61.1 R63.1 R65.1 R67.1 R71.1 U61.8 U62.8 U71.2 U71.4 U71.10 U71.13 U71.14',
'GND':'C61.2 C62.2 C63.2 C71.2 C72.2 C73.2 U72.2 U73.2 R76.2 J72.2 J61.2 J63.2 J71.2 Q71.S R75.2 U71.7 U71.11 U71.12 R62.2 R64.2 R66.2 R68.2 R72.2 R73.2 RT61.2 RT62.2 U61.4 U62.4',
'BR':'J62.2 Q61.D','T_OUT':'D61.1 J62.1 Q61.S R69.1',
'CMD':'J63.1 R74.1','DRV':'Q62.D R70.2','ENABLE':'U71.3 Q63.G R73.1 R74.2',
'GATE':'D61.2 Q61.G R69.2 R70.1','MID':'Q62.S Q63.D','ARMED':'U71.5 Q71.G R75.1','LOCK_S':'Q63.S Q71.D',
'HOT':'R61.2 R62.1 U61.2 U62.2','OPEN':'R63.2 R64.1 U61.5 U62.5',
'MON3V3':'J72.1 R76.1 U73.5',
'RST_U72':'U72.1 R77.1','RST_U73':'U73.1 R78.1','TEMP_OK':'R77.2 R78.2 U71.1 J71.1 J63.3 Q62.G R71.2 R72.1 U61.1 U61.7 U62.1 U62.7',
'TQ':'J63.4 R65.2 R66.1 RT61.1 U61.3 U61.6',
'TR':'J63.5 R67.2 R68.1 RT62.1 U62.3 U62.6'
}.items():
    require(board[name]==set(pins.split()),name)
parts={c.get('ref'):c.findtext('value') for c in root.findall('components/comp')}
for i in range(61,69):
    require(parts[f'R{i}']=={62:'1.37k 0.1%',64:'9.88k 0.1%'}.get(i,'10k 0.1%'),i)
for i in (61,62):
    require(parts[f'RT{i}']=='10k B3950',i)
for title,lower in [('caldo',1370),('freddo',9880)]:
    limits=[]
    for signs in product((-1,1),repeat=8):
        a,b,c,d,e,f,g,h=signs
        top=10000*(1+a*.001)
        bottom=10000*(1+b*.001)
        ref=lower*(1+c*.001)
        rail=5*(1+d*.05)
        x=ref/(ref+10000*(1+e*.001))+f*.005/rail
        require(0<x<bottom/(top+bottom) and rail*bottom/(top+bottom)<rail-2,'range')
        ntc=1/((1/x-1)/top-1/bottom)
        limits.append(1/(1/298.15+math.log(ntc/(10000*(1+g*.01)))/(3950*(1+h*.01)))-273.15)
    print(title,len(limits),min(limits),max(limits))
    if title=='caldo':
        require(min(limits)>65 and max(limits)<75,'caldo')
    else:
        require(max(limits)<-40,'freddo')
for q,r,cmd,aux in product((0,.09,.333,.5), (0,.09,.333,.5), (0,1),(0,1)):
    active=all(1370/11370<v<9880/19880 for v in (q,r)) and cmd and aux
    require(bool(active)==bool(q==r==.333 and cmd and aux),'logica ideale')
print('64 stati ideali')

def passo(armed,previous,cmd,temp_ok,reset_ok):
    armed=reset_ok and temp_ok and (armed or (cmd and not previous))
    return armed,cmd,armed and cmd and temp_ok

for cmd0,arm0 in product((False,True),repeat=2):
    for fault in [(False,True),(True,False),(False,False)]:
        a,p,on=passo(arm0,cmd0,True,*fault)
        require(not a and not on,'sgancio')
        for _ in range(10):
            a,p,on=passo(a,p,True,True,True)
            require(not on,'CMD bloccato')
        a,p,on=passo(a,p,False,True,True)
        require(not on,'CMD basso')
        a,p,on=passo(a,p,True,True,True)
        require(on,'nuovo fronte')
print('12 sequenze ideali di sgancio e riarmo')

for ref,version in [('U72','G50'),('U73','G33')]:
    require(parts[ref]=='TPS3808'+version+'-Q1',ref)
    require(any(group=={ref+'.4'} and name.startswith('unconnected') for name,group in board.items()),'CT')
psu=nets(ET.parse(sys.argv[3]))
require('J83.1' in psu['3V3'] and 'J82.1' in psu['AUX5'] and {'J82.2','J83.2'}<=psu['GND'],'alimentazione')
