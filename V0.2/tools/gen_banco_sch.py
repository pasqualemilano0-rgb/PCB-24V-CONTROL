import sys
from ksch import Sch
G, V = 'GND_LAB', 'VLOGIC_3V3'
R08, C08 = 'Resistor_SMD:R_0805_2012Metric', 'Capacitor_SMD:C_0805_2012Metric'
s = Sch('LTS_LED_Banco', 'LTS LED CONTROL 24V - V0.2 BANCO', '0.2', 'Solo misura 1 canale - NON PER USO STRADALE')
two = lambda a, b: {'1': a, '2': b}
MK = 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'
s.text(20, 18, 'A. Percorso di potenza unico: alimentatore da banco limitato a 2 A -> F1 -> shunt -> fanale smontato')
s.sym('Connector_Generic:Conn_01x02', 'J1', 'IN 24V BANCO', 36, 36, two('LAB_24V', G), fp=MK, fields={'MPN': '1715721'})
s.sym('Device:Fuse', 'F1', '3A', 76, 36, two('LAB_24V', 'LAB_FUSED'), rot=90, fp='Fuse:Fuse_Littelfuse-NANO2-451_453', fields={'MPN': '0451003.MRL'}, ref_at=(-3, -5))
s.sym('Device:D_Zener', 'D1', 'SMBJ33A', 112, 42, two('LAB_FUSED', G), rot=270, fp='Diode_SMD:D_SMB', fields={'MPN': 'SMBJ33A'})
s.sym('Device:R', 'R1', '0R05 1% 1W', 150, 36, two('LAB_FUSED', 'LAMP_POS'), rot=90, fp='Resistor_SMD:R_2512_6332Metric', fields={'MPN': 'WSL2512R0500FEA'}, ref_at=(-4, -8))
s.sym('Connector_Generic:Conn_01x02', 'J2', 'FANALE TEST', 196, 36, two('LAMP_POS', G), fp=MK, fields={'MPN': '1715721'})
s.sym('Connector_Generic:Conn_01x02', 'J4', 'KELVIN SHUNT', 240, 36, two('LAB_FUSED', 'LAMP_POS'), fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical')
s.text(20, 62, 'B. Misura high-side: U1 1 V/A (0-3 A, impulso ISO)   U2 10 V/A (1-300 mA, soglie 30/60 mA)   U_MON = LAMP_POS x 6.8/106.8')
for ref, name, out, x, val in (('U1', 'INA240A1D', 'I_RAW', 60, 'INA240A1EDRQ1'), ('U2', 'INA240A4D', 'I_LOW_RAW', 125, 'INA240A4EDRQ1')):
    s.sym('Amplifier_Current:' + name, ref, val, x, 86, {'1': 'LAMP_POS', '2': G, '3': G, '4': G, '5': out, '6': V, '7': G, '8': 'LAB_FUSED'},
          fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', fields={'MPN': val}, ref_at=(6, -9))
for ref, val, x, net in (('C1', '100nF', 170, V), ('C2', '1uF', 195, V), ('C6', '100nF', 220, V)):
    s.sym('Device:C', ref, val, x, 86, two(net, G), fp=C08, fields={'Spec': 'X7R 25V'})
s.text(20, 111, 'C. Filtri verso oscilloscopio/ADC (I: 16 kHz, U: 2.5 kHz)')
for i, (r, c, rv, a, b) in enumerate((('R2', 'C3', '1k', 'I_RAW', 'I_MON'), ('R3', 'C4', '1k', 'I_LOW_RAW', 'I_LOW'), ('R4', 'C5', '100k 1%', 'LAMP_POS', 'U_MON'))):
    s.sym('Device:R', r, rv, 35 + 50 * i, 132, two(a, b), fp=R08)
    s.sym('Device:C', c, '10nF', 57 + 50 * i, 132, two(b, G), fp=C08, fields={'Spec': 'X7R 50V'})
s.sym('Device:R', 'R5', '6.8k 1%', 180, 132, two('U_MON', G), fp=R08)
s.sym('Connector_Generic:Conn_01x06', 'J3', '3V3 GND I I_LOW U GND', 222, 132, dict(zip('123456', (V, G, 'I_MON', 'I_LOW', 'U_MON', G))),
      fp='Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical')
for i, n in enumerate((V, G, 'LAB_24V', 'LAB_FUSED')):
    s.sym('power:PWR_FLAG', f'#FLG0{i + 1}', 'PWR_FLAG', 30 + 28 * i, 156, {'1': n})
s.text(20, 178, 'NESSUN CARICO COMPENSATIVO. NON COLLEGARE A TRATTORE O RIMORCHIO INSTALLATO.', 2.2)
s.text(20, 184, 'Inversione polarita: D1 conduce, limite 2 A del banco (F1 = riserva). 3.3 V regolati esterni.')
s.save(sys.argv[1])
