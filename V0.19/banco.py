import csv,sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
from sequenza import Sequenza,nuovo,Avvio,Consensi,Memoria,Caso,valuta,root

def ciclo(path,d=1,errore=None,quando=None,taglio=None):
    nuovo(path)
    k=Sequenza(path)
    test=Avvio(Memoria(0,'PULITO'))
    uscite=[]
    on=250
    for t in range(380):
        if taglio==t:
            k.chiudi()
            break
        if t>=235:
            pronto=test.campione(t,1/3,1/3,True,Consensi(*([True]*8)))
        else:
            pronto=False
        x=dict(a=24,b=24 if on+d<=t<on+30+2*d else 0,
               richiesta=on<=t<on+d+29,ok=True,wd=True,hw=True,
               zero=not(on+d+9<t<=on+d+29),pronto=pronto)
        ms=t
        if t==quando:
            if errore=='ritardo': ms+=1
            elif errore=='adc': x['b']=12
            else: x[errore]=not x[errore]
        out=k.tick(ms,**x)
        uscite.append(out)
        if k.fase in ('FINE','BLOCCO'):
            break
    return k.fase,uscite

def matrice():
    print('V,mA,risposta_ms,V018_ms,V019_pausa_valida_ms,V019_freddo_ms,RUN_ms,entro_100ms,boot30_ms,entro_100ms_boot30')
    with TemporaryDirectory() as tmp:
        for d in (1,3,5,10):
            fase,u=ciclo(Path(tmp)/str(d),d)
            impulsi=[t for t,(_,_,run) in enumerate(u) if run]
            assert fase=='FINE' and impulsi==list(range(259+d,279+d))
            ritardo=impulsi[0]-250
            with open(root/'V0.18/prove.csv') as f:
                for r in csv.DictReader(f):
                    v,i=int(r['V']),int(r['mA'])
                    if not r['pronto_ms']:
                        print(f'{v},{i},{d},,,,0,0,,0')
                        continue
                    diag=v*(2/210+1/47)/.99
                    c=Caso(volt=v,limite_ma=i,iq_ma=.5+diag,eta=.85,attiva_mw=60)
                    pre=valuta(c)
                    eco=valuta(replace(c,attiva_mw=30))
                    assert pre['margine_mJ']>0 and eco['pronto_ms']<pre['pronto_ms']
                    # Riserva prudenziale con carico pieno per tutto il ciclo.
                    carico=60+3.465*(3.465-1.3)/(.180*.99)+2*3.465**2/(48*.99)
                    pieno=valuta(replace(c,attiva_mw=carico))
                    assert pieno['margine_mJ']>0 and pieno['pronto_ms']==float(r['pronto_ms'])
                    t30=eco['pronto_ms']+ritardo
                    prima=float(r['pronto_ms'])+14+d
                    caldo=pre['pronto_ms']+ritardo
                    freddo=pre['pronto_ms']-15+250+ritardo
                    print(f'{v},{i},{d},{prima:.3f},{caldo:.3f},{freddo:.3f},{len(impulsi)},{int(caldo<100)},{t30:.3f},{int(t30<100)}')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Disattivare -O')
    matrice()
