"""Confronto offline. Nessun comando di potenza."""
import sys,math
from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'V0.17'),str(root/'V0.13')]
from contatto import Interblocco,nuovo
from consumo import Caso,valuta

def feedback(a,b):
    if any(type(x) not in (int,float) or not math.isfinite(x) for x in (a,b)):
        return None
    if not 16<=a<=34 or not 0<=b<=35:
        return None
    if b<=.1*a:
        return 248
    if .90*a<=b<=1.10*a:
        return 570
    return None

def verifica(path):
    reti={n.get('name').lstrip('/'):{x.get('ref')+'.'+x.get('pin') for x in n}
          for n in ET.parse(path).findall('nets/net')}
    for nome,pins in {'A':'J183.1 Q181.D R187.1','B':'J183.2 Q182.D R190.1 R193.1',
        'GATE':'J182.4 R182.1 Q181.G Q182.G','SRC':'J182.3 R182.2 Q181.S Q182.S',
        'LED_A':'R181.2 J182.1','LED_K':'J182.2 Q183.D','MID':'Q183.S Q184.D',
        '3V3':'J181.1 R181.1','G0':'R183.2 R184.1 Q183.G','G1':'R185.2 R186.1 Q184.G',
        'REQ':'J181.3 R183.1','WD_OK':'J181.4 R185.1',
        'ADC_A':'R188.2 R189.1 C181.1 J181.5','ADC_B':'R191.2 R192.1 C182.1 J181.6',
        'DIV_A':'R187.2 R188.1','DIV_B':'R190.2 R191.1',
        'GND':'Q184.S J181.2 R184.2 R186.2 C181.2 C182.2 R189.2 R192.2 R193.2'}.items():
        assert reti[nome]==set(pins.split()),(nome,reti[nome])
    for v in (18,24,28,32):
        for x,y,z,w in product((.99,1.01),repeat=4):
            a=v*21*x/(20*y+x)
            b=v*21*z/(20*w+z)
            assert feedback(a,b)==570 and feedback(a,0)==248
    for a,b in [(0,0),(24,12),(24,33),(24,-1),(None,24),(24,float('nan'))]:
        assert feedback(a,b) is None
    with TemporaryDirectory() as d:
        for guasto in ('normale','corto','aperto','perdita','residuo','intermedio','wd'):
            p=Path(d)/guasto
            nuovo(p)
            k=Interblocco(p)
            for t in range(90):
                a=0 if guasto=='perdita' and t==15 else 24
                b=24 if 6<=t<32 else 0
                if guasto=='corto' or (guasto=='residuo' and t>=32): b=24
                if guasto=='aperto': b=0
                if guasto=='intermedio' and t==15: b=12
                req,arm=k.passo(t,feedback(a,b),5<=t<30,True,
                              not (t==15 and guasto=='wd'),not(14<=t<30 and b==24))
                if arm: assert req and b==24 and a==24
                if guasto=='normale': assert arm==(10<=t<30)
            riavvio=Interblocco(p)
            assert riavvio.fase==('VERIFICA' if guasto=='normale' else 'BLOCCO')
            riavvio.chiudi()

def confronto():
    print('V,mA,margine_17_mW,margine_18_mW,limite_minimo_mA,pronto_ms,esito_V013')
    vecchi=nuovi=candidati=0
    for v,i in product((18,24,28,32),(5,10,20)):
        # Due partitori e scarica di B, tutti al limite resistivo inferiore.
        diag=v*(2/210+1/47)/.99
        carico=60+3.465*(3.465-1.3)/(.180*.99)+2*3.465**2/(48*.99)
        prima=(v-2)*(i-.5)*.85-360-60-3.3**2/1.33
        dopo=(v-2)*(i-.5-diag)*.85-carico
        soglia=.5+diag+carico/((v-2)*.85)
        r=valuta(Caso(volt=v,limite_ma=i,iq_ma=.5+diag,eta=.85,attiva_mw=carico))
        assert (dopo>0)==(soglia<i)==(r['esito']!='POTENZA')
        vecchi+=prima>0
        nuovi+=dopo>0
        candidati+=r['esito']=='CANDIDATO'
        print(f"{v},{i},{prima:.2f},{dopo:.2f},{soglia:.3f},{r['pronto_ms'] or ''},{r['esito']}")
    print(vecchi,nuovi,candidati,file=sys.stderr)
    assert vecchi==2 and nuovi>vecchi

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Disattivare -O')
    verifica(sys.argv[1])
    confronto()
