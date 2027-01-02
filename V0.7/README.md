# V0.7 · Interblocco termico a riarmo sul fronte

Studio elettronico a un canale, variante della V0.6 per J4 della V0.4. Lasciare JP1 e JP2 assenti. Non fabbricare o installare. Restano valide le interfacce J61–J63 e le precauzioni della [V0.6](../V0.6/README.md). J61 richiede ancora 5 V regolati di laboratorio. Nessun ingresso a 24 V su J61 o J63.

## Riavvio

U71A campiona un 1 sul fronte di salita di ENABLE. TEMP_OK basso azzera U71A e interrompe il comando di Q62. Q71 aggiunge il consenso memorizzato in serie a Q63. Dopo il rilascio del reset, CMD fermo alto non produce un nuovo fronte nel modello ideale. U72 è il candidato per il reset all'avvio e in sottotensione. J71 consente solo di forzare il reset verso massa con uscita open drain. TEMP_OK ora include anche il reset di alimentazione.

Il circuito non misura il tempo di raffreddamento. Un impulso spurio o un nuovo fronte prematuro può riarmare lo stadio. Il supervisore deve mantenere CMD basso durante l'avvio, verificare gli ingressi e rispettare i tempi di recupero del flip-flop. Mancano prove di salita lenta, disturbi, reset breve, alimentazioni parziali e guasti MOSFET. Verificare anche la tensione inversa gate-source su Q62/Q63 a nodi flottanti. Convalidare le soglie logiche, il carico della rete TEMP_OK, la corrente di perdita e il pinout sui codici definitivi prima del layout. F2 rimane indipendente e da dimensionare.

Riferimenti di studio per [U71](https://www.ti.com/lit/ds/symlink/sn74hc74-q1.pdf) e [U72](https://www.microchip.com/en-us/product/MCP120).

## Campo termico

R64 passa a 9,88 kΩ, valore teorico allo 0,1%. Il modello statico V0.6 aggiornato calcola la soglia fredda tra −63,80 e −42,00 °C e la calda tra 71,80 e 74,44 °C. Sono estremi di calcolo. A −40 °C il margine minimo è circa 2 °C. La soglia vicina al circuito aperto aumenta la sensibilità a dispersioni e carico ADC. Verificare a freddo con NTC reali, cablaggio umido, sonda aperta e ADC collegato. Non è dimostrata l'idoneità automotive.

## Memoria e verifica

Usare memoria.Persistente nel simulatore Python a processo singolo. Inizializzare un archivio nuovo solo per un nuovo banco con memoria.inizializza. Il modello registra in SQLite le transizioni della sessione e il conteggio degli eventi. In caso di sessione interrotta o archivio mancante, il consenso resta negato. Un arresto ordinato richiede conferma esplicita di uscita già spenta. Un evento salvato ammette il recupero solo con autorizzazione, conferme valide e 30 s continuativi sotto 50 °C. Il secondo evento blocca. Il controllo in termica.py da solo rimane volatile. Nessuna EEPROM o uscita fisica è pilotata. Non sono coperti corruzioni semanticamente valide, rollback dell'archivio e accessi concorrenti.

Eseguire `bash V0.7/check.sh` dalla radice con KiCad 10.0.8, librerie standard e Python 3. Verificati ERC senza violazioni, riproducibilità di schema e BOM, collegamenti J4, 512 combinazioni statiche, 64 stati ideali della finestra, 12 sequenze logiche e 13 test Python. Le sequenze sono un modello booleano separato dalla verifica della netlist. Mancano simulazione dinamica, firmware su MCU, watchdog fisico, alimentazione protetta da 24 V e collaudo di laboratorio.
