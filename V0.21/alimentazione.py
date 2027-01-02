"""Confronto conversione AUX5 -> 3V3. Efficienza comprensiva di corrente propria."""
from bilancio import budget,calcola,Caso
from itertools import product

def valuta(stress,eta):
    if not 0<eta<=1: raise ValueError('rendimento')
    separata=sum(budget(True,stress,False).values())
    lineare=sum(budget(True,stress,True).values())
    p33=(lineare-separata)/(5/3.3-1)
    fisso=separata-p33
    limite=p33/(30-fisso) if separata<=30 else None
    return p33,limite,fisso+p33/eta

if __name__=='__main__':
    print('profilo,eta,carico_3V3_mW,eta_minima_30mW,pausa_mW,margine_mW,esito_680')
    for s,e in product((False,True),(.66,.8,.85,.87,.9,.95,1)):
        p,limite,tot=valuta(s,e)
        minimo='impossibile' if limite is None else f'{limite:.6f}'
        r=calcola(Caso(uf=680,pausa=tot))
        print(f"{'stress' if s else 'centrale'},{e},{p:.4f},{minimo},{tot:.4f},{30-tot:.4f},{r['esito']}")
