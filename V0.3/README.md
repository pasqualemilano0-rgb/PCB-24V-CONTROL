# V0.3 — Disattivazione fisica della compensazione

Schema di studio a un canale. Nessuna PCB di potenza, nessun uso stradale. Mantenere entrambi i ponti assenti.

- Percorso fanale invariato `J1.1 → R1 → J2.1`, ritorno comune.
- Ramo di potenza `CH_IN → F1 → JP1 → ISO_MID → JP2 → BR → Q2 → R12 → Q1 → R13 → GND`.
- JP1 e JP2 sono due interruzioni in serie, entrambe DNP. Nella futura PCB tenere separate le due sedi e verificare che un singolo ponte di stagno non possa scavalcarle entrambe.
- R4 da 6,04 kΩ è un valore di studio per la soglia bassa. Con 3,3 V nominali TH_LO vale circa 0,603 V e TH_HI circa 0,905 V. L’OFF di fabbrica è indipendente dai comandi e da U2 sul percorso indicato.
- Con entrambe le interruzioni chiuse viene meno il blocco fisico. Nessuna funzione di arresto automatico in servizio è convalidata. Un profilo sconosciuto o con impulso nativo resta escluso.

## Riproduzione con KiCad 10 e Python 3

Dalla cartella V0.3, con librerie standard configurate, eseguire

```sh
set -e
kicad-cli sch erc --severity-all --exit-code-violations -o ERC.rpt LTS_LED_Compensazione.kicad_sch
kicad-cli sch export netlist --format kicadxml -o Netlist.xml LTS_LED_Compensazione.kicad_sch
python3 verifica_off.py Netlist.xml
```

Per rigenerare lo schema in una copia, usare `python3 gen_comp_sch.py copia.kicad_sch` con librerie in /usr/share/kicad/symbols.

## Limiti della verifica

Il test controlla la distinta di montaggio nella netlist e la connettività del percorso principale assumendo F1 e R1 integri. Nelle quattro combinazioni di JP1 e JP2 il fanale rimane connesso. Solo la doppia chiusura collega BR a CH_IN tramite F1. Una netlist con ISO_MID alterata è stata respinta.

La misura e il partitore R18 restano collegati. Non si presume corrente totale nulla. Da misurare assorbimento residuo e retroalimentazioni con logica presente, assente e in transitorio. Restano da verificare saturazione della misura, guasti e comportamento dinamico di U2, dimensionamento F1 e MOSFET, temperatura e compatibilità diagnostica. La simulazione V0.2 non rappresenta i due ponti aperti.
