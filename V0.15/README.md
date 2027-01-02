# V0.15 · Interruzione del ramo di compensazione

**Studio da banco. Compensazione disabilitata.** JP1, JP2 e F91–F97 assenti. Nessuna produzione o prova sul veicolo. Le versioni precedenti restano invariate.

## Integrazione proposta per singolo canale

Percorso di studio J4.1 → J62.1 → Q61 → J62.2 → J151.1 → R151 → Q151 → J151.2 → J4.2. Sostituisce il collegamento diretto J62.2 verso J4.2 della V0.11. Le reti BR a monte e a valle devono restare distinte. La variante con semiconduttori e massa comune non soddisfa il requisito di contatto isolato annotato nella V0.4. Il ramo del fanale resta separato. Alimentazione interna dal fascio posteriore, nessun nuovo filo dalla motrice. Occorre aggiornare il bilancio di consumo con questi componenti.

J152 porta AUX5, massa, PERMIT da TEMP_OK di J63.3, ARM a 5 V e due uscite di misura RUN e IMON. J153 porta CLK e massa. ARM e CLK sono stimoli interni di banco ancora da integrare. Verificare il carico del partitore da 550 kΩ su TEMP_OK, le correnti di bias e i livelli di reset. Mantenere ARM e CLK bassi all'avvio. Dopo i consensi termici, elettrici e di fanale sano, stabilizzare ARM prima del fronte positivo di CLK. Revocare ARM al termine dei 20 ms previsti o alla perdita di consenso. Restano validi i vincoli di avvio della V0.11.

U154 memorizza il fronte. U152 e U153 possono azzerarlo per sovracorrente, tempo scaduto, consenso termico perso o ARM basso. Un CLK fermo alto non riavvia l'impulso nel modello ideale. Un nuovo fronte dopo il rilascio del reset può riavviarlo anche senza un ciclo di ARM. Manca un blocco indipendente contro i fronti ripetuti. Misurare durata minima di reset, recupero, scarica di C151, avvio parziale e spegnimento di Q151.

## Calcoli riproducibili

Eseguire `bash V0.15/check.sh` dalla radice con KiCad 10 e Python 3. Rigenera schema e BOM, esegue ERC, controlla le reti incluse cinque alterazioni intenzionali, prova la logica ideale e confronta il CSV. Ripete i 22 test delle V0.12–14. Nessuna simulazione transistor o misura reale.

- [INA240A1-Q1](https://www.ti.com/lit/ds/symlink/ina240-q1.pdf) con 50 mΩ e guadagno 20 produce nominalmente 1 V/A. Soglia calcolata 1,197–1,370 A. Margine inferiore di soli 36 mA circa sul picco di studio di 1,161 A.
- R158 e C151 danno 23,063–28,025 ms. Con ulteriori 0,5 ms ipotetici per rilevamento e interruzione si arriva a 28,53 ms. L'obiettivo di confronto è 30 ms. Il ritardo di 0,5 ms non è garantito.
- Estremi indipendenti ipotizzati per AUX5 ±5%, partitori di soglia e R158 ±0,1%, shunt ±1%, guadagno ±0,2%, errore equivalente ±5 mV, C151 ±5%, residuo 0–100 mV e RUN alto 97–100% di AUX5. Verificare deriva, offset, capacità sotto polarizzazione e rumore.
- Il CSV assume conduzione piena a partire dal fronte, R12 ±5%, R13 nominale, F1 freddo e altri percorsi ideali. A 18 V si ottengono 1,103–1,233 A complessivi, con sgancio per corrente incerto. A 24, 28 e 32 V il modello supera la soglia anche al minimo. L'energia di R12 usa I²Rt fino allo sgancio ipotizzato. I tempi rapidi valgono solo se la catena di misura funziona e la corrente sale subito.

## Fusibili e limiti

Confronto preliminare con [Littelfuse 451/453](https://www.littelfuse.com/~/media/electronics/datasheets/fuses/littelfuse_fuse_451_453_datasheet.pdf.pdf), resistenza fredda e I²t nominale di fusione. Il singolo impulso rettangolare di 1,161 A per 20 ms vale 0,02696 A²s. Per 0,5 / 0,63 / 0,75 / 1 A equivale al 32,72 / 19,52 / 12,58 / 4,47% del valore nominale. Solo 0,5 A raggiunge il doppio della corrente nominale in tutti i casi a 18 V. Il limite di apertura a 2× è 5 s per questi calibri, insufficiente a garantire 30 ms. La percentuale non garantisce durata a impulsi ripetuti.

F1 resta da selezionare con tensione DC, corrente presunta di corto, potere di interruzione, temperatura e vita a impulsi. Per F2 servono il modello esatto, la curva tempo-temperatura e il contatto termico reale. Q151 può interrompere un guasto a valle solo se rimane comandabile. Un corto D-S di Q151 o un guasto al suo driver può rendere inefficaci entrambe le protezioni di questa pagina. Uno shunt in corto elimina la misura, un condensatore in corto elimina il timeout. Il modello non copre il corto di R12, la SOA, i transitori o la perdita di alimentazione.

Prima del prototipo verificare su carico controllato corrente, VGS, VDS, energia, tempi e temperatura nelle condizioni peggiori. Confermare che un guasto reale al fanale resti diagnosticabile, che la luce continui a funzionare quando la compensazione è esclusa e che non vi siano ritorni fra canali.
