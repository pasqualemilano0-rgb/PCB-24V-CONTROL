# V0.9 · Alimentazione a fine paraurti

Vincolo confermato il 2 gennaio 2027. Usare esclusivamente il cablaggio già presente nella zona posteriore del rimorchio. Nessun filo aggiuntivo dal trattore. La V0.8 rimane riferimento storico. Questa variante studia il caso più restrittivo, senza positivo continuo disponibile.

**Esito negativo per l'alimentazione continua dalla sola freccia.** Studio di banco con F91–F97 non montati, quindi conversione disalimentata. Nessuna autorizzazione alla fabbricazione o al collegamento su veicolo. Non montare ponti. Conservare JP1 e JP2 assenti.

## Percorso elettrico ipotizzato

J91 e J92 sono connettori logici, non il pinout reale. I pin 1–7 rappresentano freccia SX/DX, posizione SX/DX, stop, retro e retronebbia. Il pin 8 rappresenta una massa comune da verificare. Nessuna unione di rami OEM, inclusi eventuali stop separati e targa. Confermare polarità, masse e pilotaggio prima di scegliere i connettori fisici SX/DX. Nessun prelievo da ABS/EBS o CAN.

Il passante comprende solo lo studio dell'alimentazione. Nella futura integrazione lo shunt va sul percorso del fanale, a valle del prelievo, senza un passante parallelo che lo escluda. La diagnostica del trattore vede anche il prelievo. Il corto di un diodo è considerato nel modello ideale tramite due diodi per ramo. Non sono simulati perdite inverse, correnti spurie, guasti comuni, capacità parassite, distribuzione del carico o diagnostica a freddo. La TVS comune non protegge ogni ingresso né garantisce protezione dal load dump.

## Risultati

Eseguire `bash V0.9/check.sh` dalla radice con KiCad 10 e Python 3. Lo script usa V0.3/ksch.py e verifica le interfacce con V0.4 e V0.7. ERC senza violazioni, mutazione di D91 rilevata. Il grafo ideale esplora 128 combinazioni delle luci, 15 stati dei diodi (integri o singolo corto) e due configurazioni dei prelievi (tutti assenti o ipoteticamente presenti). Nessun ritorno tra i positivi in 3840 stati.

A 24 V, con due cadute ipotizzate di 1 V, rendimento 80%, capacità nominale 10,1 µF e arresto del modello a 9 V:

| Potenza uscita | Prelievo a regime | Autonomia ideale del bus |
|---|---|---|
| 0,30 W | 17,05 mA | 5,43 ms |
| 1,25 W | 71,02 mA | 1,30 ms |

Esempi senza correnti di riposo o spunto. La pausa di 500 ms è un caso di studio. La capacità ideale stampata dallo script non è un valore da montare. Ricaricarla richiederebbe ulteriore corrente e potrebbe alterare il rilevamento guasti. Anche una riserva carica non risolve il primo lampeggio dopo una lunga sosta. Il supervisore V0.7 richiede 30 s continuativi e può bloccare la sessione dopo un'interruzione improvvisa. Non ridurre i tempi o cancellare i blocchi per forzare l'avvio.

## Prossima decisione

Verificare sullo schema OEM se nel fascio posteriore esiste già un positivo servizi autorizzato, presente anche con le posizioni spente. In tal caso valutare la V0.8 localmente senza nuovi cavi. Se esistono solo linee luci, studiare un circuito a bassissimo assorbimento con gestione esplicita di avvio e spegnimento e mantenere la compensazione OFF fino alla verifica del primo impulso, degli avvisi con fanale guasto e del comportamento a freddo. Raccogliere forme d'onda a luci spente, singola freccia, emergenza e luci combinate. Per la sede meccanica verificare spruzzi, condensa, vibrazioni, scarico di trazione e spazio ai connettori. Nessun grado IP dimostrato.

Riferimento di principio per la selezione delle alimentazioni e il blocco dei ritorni: [Texas Instruments SLYT848](https://www.ti.com/lit/an/slyt848/slyt848.pdf).
