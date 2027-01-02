"""Variante a reti invariate degli schemi KiCad di studio."""
from pathlib import Path
import re,sys
root=Path(__file__).resolve().parents[1]
schemi={'Termica':'V0.11','Ramo':'V0.16','Protezione':'V0.16'}
valori={k:'TLV9022-Q1' for k in ('U2','U61','U62','U152','U153','U161')}
valori.update(dict(RT61='33k B3950',RT62='33k B3950',R7='47k'))
for n,k in [(61,100),(62,13.7),(65,33),(66,33),(67,33),(68,33),
            (154,290),(155,100),(156,150),(157,100)]:
    valori['R'+str(n)]=f'{k}k 0.1%'
for n,k in ((3,270),(4,13.7),(5,270),(6,21)):
    valori['R'+str(n)]=f'{k}k 1%'

def genera(out):
    trovati=set()
    for nome,versione in schemi.items():
        path=root/versione/(nome+'.kicad_sch')
        righe=path.read_text().splitlines(keepends=True)
        for i,line in enumerate(righe):
            if i==0:
                line=line.replace(versione,'V0.21').replace('(rev "'+versione[1:]+'")','(rev "0.21")').replace('2027-01-01','2027-01-02')
            if line.startswith('(symbol (lib_id'):
                ref=re.search(r'\(property "Reference" "([^"]+)"',line)[1]
                if ref in valori:
                    line,n=re.subn(r'\(property "Value" "[^"]+"','(property "Value" "'+valori[ref]+'"',line)
                    if n!=1: raise ValueError(ref)
                    trovati.add(ref)
            if nome=='Termica':
                line=line.replace('NTC 10k','NTC 33k').replace('collettore aperto','drain aperto').replace('J62.1 verso J4.1 (T_OUT), J62.2 verso J4.2 (BR)','J62.1 verso J5.1, J62.2 verso J151.1').replace('"J4 V0.4"','"Serie J5"')
            if nome=='Protezione' and line.startswith('(text '):
                line=line.replace('open collector','open drain')
            righe[i]=line
        (out/path.name).write_text(''.join(righe))
    if trovati!=set(valori): raise ValueError(set(valori)-trovati)

if __name__=='__main__': genera(Path(sys.argv[1]))
