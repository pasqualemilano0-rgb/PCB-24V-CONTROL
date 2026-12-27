#!/usr/bin/env python3
"""Studio compensazione impulsiva (ISO 13207-1), ngspice. Modelli comportamentali: NON sostituiscono il banco."""
import csv, math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
VAL = dict(Rs=.22, Rb=1e6, Ra=100e3, Rc=3.92e3, RL=15)

def net(u=24, lamp='0.3', cmdA=(100, 120), cmdB=(98, 121), vcc=3.3, q1s=0, q2s=0, vth=1.15, pmos_v=0, out='x'):
    """cmd=None: nessun comando; cmd=(a,None): bloccato attivo da a."""
    def pw(cmd, lo, hi):
        if cmd is None: return f'dc {lo}'
        a, e = cmd; s = f'pwl(0 {lo} {a}m {lo} {a+.01}m {hi}'
        return s + (')' if e is None else f' {e}m {hi} {e+.01}m {lo})')
    return f'''* comp
Vs src 0 pwl(0 0 1m {u})
Rs0 src chin 0.05
VF chin br 0
* misura solo corrente fanale (a valle della presa del sink)
Rsh chin lampp 0.05
Blamp lampp 0 I = 0.5*(1+tanh((v(lampp)-10)*2))*({lamp})
Vnat nat 0 pwl(0 0 100m 0 100.1m 0.96 120m 0.96 120.1m 0)
Clp lampp 0 1n
Vcc vcc 0 {vcc}
Bina iraw 0 V = min(max(50*(v(chin)-v(lampp)),0.001),max(v(vcc)-0.1,0.001))
Rf iraw imon 1k
Cf imon 0 10n
Rl1 vcc thlo 27k
Rl2 thlo 0 6.04k
Rh1 vcc thhi 27k
Rh2 thhi 0 10.2k
Binh inh_drv 0 V = 1 - 0.25*(1+tanh((v(imon)-v(thlo))*2k))*(1+tanh((v(thhi)-v(imon))*2k))
Rpu vcc inh 10k
Binh2 inh 0 I = v(inh_drv)*v(inh)/30
* setpoint I = a + b*U
Ra vcc vset {VAL['Ra']}
Rb chin vset {VAL['Rb']}
Rc vset 0 {VAL['Rc']}
M3 vset g3 0 0 BSS
Rg3 vcc g3 150k
Cg3 g3 mcua 1u
Va mcuai 0 {pw(cmdA, vcc, 0)}
Rva mcuai mcua 1k
* abilitazione ramo PMOS
Vb mcubi 0 {pw(cmdB, 0, vcc)}
Rvb mcubi mcub 1k
Cg4 g4 mcub 1u
Rg4 g4 0 100k
D4 g4 inh DS
M4 d4 g4 0 0 BSS
Rd4 d4 g2 47k
Rgs2 g2 br 47k
Dz g2 br DZ
M2 pd g2 br br PM
{'Rq2s pd br 0.05' if q2s else ''}
RL pd nd {VAL['RL']}
M1 nd g1 s1 s1 NM
{'Rq1s nd s1 0.05' if q1s else ''}
Rsns s1 0 {VAL['Rs']}
* op-amp 1 MHz, uscita 0..Vcc
Bea x1 0 V = 1e5*(v(vset)-v(inm))
* bias 3.3 mV: uscita op-amp bassa a riposo (copre offset max 1.6 mV)
Rin s1 inm 10k
Rbi vcc inm 10meg
Rea x1 x2 1k
Cea x2 0 15.9u
Dcl x2 vcc DI
Dcl2 0 x2 DI
Bout oa 0 V = min(max(v(x2),0),v(vcc))
Rg1 oa g1 100
Cg1 g1 s1 1n
Cg2 br g2 1n
.model NM nmos(level=1 vto=1.6 kp=10)
.model PM pmos(level=1 vto=-2.5 kp=5)
.model BSS nmos(level=1 vto={vth} kp=0.3)
.model DS d(is=1e-7 rs=2)
.model DI d(is=1e-12 n=0.05)
.model DZ d(bv=15 is=1e-14)
.options reltol=1e-3 method=gear
.control
tran 50u 400m 0 50u
wrdata {out} i(VF) v(imon) v(lampp) v(nd) v(s1) i(Vs)
quit
.endc
.end
'''

def run(case):
    name, kw = case
    with tempfile.TemporaryDirectory() as d:
        f = d + '/c.cir'; open(f, 'w').write(net(**kw, out='o.data'))
        r = subprocess.run(['ngspice', '-b', f], cwd=d, capture_output=True, text=True, timeout=55)
        if not os.path.exists(d + '/o.data'): sys.exit(name + r.stdout[-1500:] + r.stderr[-1500:])
        rows = [[float(x) for x in l.split()] for l in open(d + '/o.data')]
    if rows[-1][0] < .399: sys.exit(name + ': simulazione interrotta ' + r.stderr[-800:])
    t = [r[0] for r in rows]; ib = [r[1] for r in rows]; oem = [-r[11] for r in rows]
    at = lambda v, x: v[min(range(len(t)), key=lambda k: abs(t[k] - x))]
    on = [k for k in range(len(t)) if ib[k] > .1]
    e = sum((t[k] - t[k-1]) * ib[k] * rows[k][5] for k in range(1, len(t)))
    return name, kw, dict(I_sink_110ms=at(ib, .110), I_OEM_110ms=at(oem, .110), on_ms=1e3 * sum(t[k] - t[k-1] for k in on if k),
                          t_on=1e3 * t[on[0]] if on else None, t_off=1e3 * t[on[-1]] if on else None, I_sink_300ms=at(ib, .3), I_max=max(ib), E_J=e), (t, ib, oem)

target = lambda u: .857 + (1.094 - .857) * (u - 18) / 14
NAT = '0.3 + v(nat)'
STUCK = dict(cmdA=(100, None), cmdB=(98, None))
CASES = [(f'sano {u}V', dict(u=u)) for u in (18, 24, 28, 32)] + [
    ('fanale aperto', dict(lamp='0')),
    ('fanale parziale 0.2A', dict(lamp='0.2')),
    ('fanale sovracorrente 0.6A', dict(lamp='0.6')),
    ('3V3 assente', dict(vcc=0)),
    ('MCU bloccato ON, sano, Vth min', dict(**STUCK, u=32, vth=.8)),
    ('MCU bloccato ON, sano, Vth max', dict(**STUCK, u=32, vth=1.5)),
    ('MCU bloccato ON, fanale aperto', dict(**STUCK, lamp='0')),
    ('Q1 in corto, fanale aperto', dict(q1s=1, lamp='0')),
    ('Q2 in corto, fanale aperto, MCU senza comando', dict(q2s=1, lamp='0', cmdA=None, cmdB=None)),
    ('Q2 in corto, fanale aperto, MCU comanda (doppio guasto)', dict(q2s=1, lamp='0')),
    ('Q1+Q2 in corto, fanale aperto (doppio guasto, prima di F1)', dict(q1s=1, q2s=1, lamp='0', cmdA=None, cmdB=None)),
    ('lampada con impulso ISO nativo, sana', dict(lamp=NAT)),
    ('lampada con impulso ISO nativo, guasta autodiagnosticata', dict(lamp='0.3')),
]
if __name__ == '__main__':
    with ThreadPoolExecutor(os.cpu_count()) as ex: res = list(ex.map(run, CASES))
    with open(HERE + '/risultati_comp.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['caso', 'U', 'I_ISO_atteso_A', 'I_sink_110ms_A', 'err_%', 'I_OEM_110ms_A', 't_on_ms', 't_off_ms', 'durata_ms', 'I_sink_300ms_A', 'I_max_A', 'E_J'])
        for n, kw, m, _ in res:
            u = kw.get('u', 24); tg = target(u); r = lambda v, k=3: '' if v is None else round(v, k)
            w.writerow([n, u, r(tg), r(m['I_sink_110ms']), r(100 * (m['I_sink_110ms'] / tg - 1), 1) if m['I_sink_110ms'] > .5 else '', r(m['I_OEM_110ms']), r(m['t_on'], 1), r(m['t_off'], 1), r(m['on_ms'], 1), r(m['I_sink_300ms']), r(m['I_max']), r(m['E_J'])])
    R = {n: m for n, _, m, _ in res}; ok = lambda c, t: print('PASS' if c else 'FAIL', t) or c
    A = [ok(all(abs(R[f'sano {u}V']['I_sink_110ms'] / target(u) - 1) < .06 for u in (18, 24, 28, 32)), 'ampiezza impulso entro +/-6% ISO fig.3, 18-32 V'),
         ok(all(95 <= R[f'sano {u}V']['t_on'] <= 100.5 and 119.5 <= R[f'sano {u}V']['t_off'] <= 125 for u in (18, 24, 28, 32)), 'tempi entro T3-T4 (95-125 ms), copre T1-T2'),
         *[ok(R[n]['I_max'] < .03, f'nessun impulso: {n}') for n in ('fanale aperto', 'fanale parziale 0.2A', 'fanale sovracorrente 0.6A', '3V3 assente', 'MCU bloccato ON, fanale aperto', 'Q1 in corto, fanale aperto', 'Q2 in corto, fanale aperto, MCU senza comando')],
         *[ok(R[n]['on_ms'] < 125 and R[n]['I_sink_300ms'] < .03, f'spegnimento hardware: {n}') for n in R if 'sano, Vth' in n],
         ok(R['lampada con impulso ISO nativo, sana']['on_ms'] < 3, 'lampada ISO sana: nessun doppio impulso')]
    if R['lampada con impulso ISO nativo, guasta autodiagnosticata']['I_sink_110ms'] > .5:
        print('PERICOLO CONFERMATO: con lampada ISO nativa guasta il modulo genererebbe un impulso falso -> profilo OFF obbligatorio')
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        sel = ['sano 24V', 'fanale aperto', 'fanale parziale 0.2A', 'MCU bloccato ON, sano, Vth max', 'lampada con impulso ISO nativo, sana', 'lampada con impulso ISO nativo, guasta autodiagnosticata']
        W = {n: w for n, _, _, w in res}; fig, ax = plt.subplots(3, 2, figsize=(11, 7.5), sharex=True, sharey=True)
        for a, n in zip(ax.flat, sel):
            t, ib, oem = W[n]; a.axvspan(95, 125, color='#e8e8e4'); a.plot([1e3 * x for x in t], oem, color='#2a78d6', lw=1.8); a.set_title(n, fontsize=9, loc='left')
            a.set_xlim(0, 250); a.set_ylim(-.05, 1.6); a.grid(alpha=.25); a.spines[['top', 'right']].set_visible(False)
        for a in ax[-1]: a.set_xlabel('ms dall\'accensione')
        for a in ax[:, 0]: a.set_ylabel('A visti dal trattore')
        fig.suptitle('Corrente totale vista dalla diagnostica (simulazione). Banda grigia: finestra ISO 95-125 ms', fontsize=10); fig.tight_layout(); fig.savefig(HERE + '/forme_onda.png', dpi=130)
    except ImportError: print('matplotlib assente: grafico saltato')
    sys.exit(not all(A))
