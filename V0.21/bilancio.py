"""Potenza a regime in pausa. Le correnti dei componenti sono in mA."""
import sys,csv
from pathlib import Path
from itertools import product
from genera import root
sys.path.insert(0,str(root/'V0.20'))
from riserva import calcola,Caso

def budget(eco,stress,ldo):
    a,b=(5.25,3.465) if stress else (5,3.3)
    v=b if not ldo else a
    ina=2.6 if stress else 1.8
    cmp=(.070 if stress else .032) if eco else (.8 if stress else .4)
    ntc=33 if eco else 10
    f=10 if eco else 1
    r7=47 if eco else 10
    # In pausa ARM e CLK bassi, WAIT a regime, TEMP_OK alto, ARMED alto.
    return {
        'U1_U151':ina*(a+v),
        'U2_U61_U62_U152_U153_U161':cmp*(v+5*a),
        'U3':v*(.085 if stress else .060),
        'U71_U154':2*a*.080,
        'U72_U73':2*a*(.006+.0017),
        'R61_R64':a*a*(1/(11.37*f)+1/19.88),
        'sonde':2*a*a/(ntc*(1 if stress else 1.5)),
        'R154_R157':a*a*(1/39+1/25)/f,
        'R166_R169_R172':a*a*(1/500+1/100),
        'R163_R173':2*a*a/10,
        'R71_R72_R159_R160_R75':a*a*(1/(10+1/(1/100+1/550))+1/100),
        'R3_R7':v*b*((1/28.37+1/29.1)/f+1/r7),
        'R16_R17_R76':v*b*(1/10000+1/100+1/100),
        'quota_logica':5 if stress else 3,
    }

def scrivi(out):
    righe=[]
    for eco,stress,ldo in product((False,True),repeat=3):
        v=budget(eco,stress,ldo)
        mw=sum(v.values())
        r=calcola(Caso(uf=680,pausa=mw)) if mw<=60 else dict(esito='BASE_INSUFFICIENTE',saldo_mJ='')
        righe.append(dict(versione='V021' if eco else 'precedente',
            profilo='stress' if stress else 'centrale',linea3V3='LDO' if ldo else 'separata',
            **{k:round(x,4) for k,x in v.items()},totale_mW=round(mw,4),
            margine_30_mW=round(30-mw,4),esito_680=r['esito'],saldo_mJ=r['saldo_mJ']))
    with open(out/'bilancio.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=righe[0],lineterminator='\n')
        w.writeheader()
        w.writerows(righe)
    with open(out/'intervalli.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['profilo','V','mA','on_ms','off_ms','uF','pausa_mW','esito','continuita','saldo_mJ'])
        for stress,v,i,on,u in product((False,True),(18,24,28,32),(5,10,20),(250,500,750),(470,680,1000,1500,2200)):
            p=sum(budget(True,stress,False).values())
            r=calcola(Caso(v,i,on,1000-on,u,pausa=p))
            w.writerow(['stress' if stress else 'centrale',v,i,on,1000-on,u,round(p,4),r['esito'],r['continuita'],r['saldo_mJ']])

if __name__=='__main__': scrivi(Path(sys.argv[1]))
