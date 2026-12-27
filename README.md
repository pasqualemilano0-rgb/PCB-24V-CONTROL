# PCB-24V-CONTROL
LTS LED CONTROL 24V Multibrand. **Solo banco: non fabbricare, non installare su veicoli.**

- `V0.1/` base originale, invariata (PCB, concept 7 canali, box)
- `V0.2/docs/RELAZIONE_GO_NO-GO.md` decisione, BOM, render
- `V0.2/Banco_1CH/` misura a 1 canale: schema, PCB instradata, ERC/DRC (KiCad 10)
- `V0.2/Compensazione_Studio/` schema della compensazione, senza PCB
- `V0.2/Sim/sim_comp.py` simulazioni ngspice con controlli PASS/FAIL
- `V0.2/Box_FitCheck/fit_check.scad` interferenza PCB/box
- `V0.2/tools/` generatori: `build_sch.sh`, `gen_banco_pcb.py`, `check_pcb.sh`. **Rigenerare sovrascrive le modifiche fatte in KiCad.**
