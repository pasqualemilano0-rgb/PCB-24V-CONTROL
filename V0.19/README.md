# V0.19 · Preparazione e impulso separati

**Solo simulazione offline.** Nessun GPIO, firmware o intervento sul cablaggio. JP1, JP2 e F91–F97 assenti, J4 aperto e compensazione esclusa. Lo studio non autorizza produzione o impiego sul veicolo.

## Cosa cambia

La V0.18 sottraeva la preparazione alla durata utile. Qui le cinque letture di riposo avvengono durante la pausa, mentre la richiesta di chiusura resta inibita fino al termine dei controlli. La fase PRESA mantiene il limite di 40 ms della V0.17 e richiede cinque campioni consecutivi validi. PREPARA alza ARM per 5 ms a corrente nulla. Solo allora un fronte CLK avvia il conteggio di 20 ms di ATTIVO. Al termine cadono ARM e RUN e si verifica l'assenza di corrente al campione successivo, prima del rilascio del comando J4. Occorrono cinque riscontri di riposo per registrare una fine pulita.

La richiesta simulata deve restare valida fino al termine e cadere al ventesimo millisecondo di RUN. Una revoca anticipata o una richiesta bloccata alta spegne le uscite e memorizza il guasto. Il generatore di banco conosce il momento di presa. Su hardware occorre coordinare la richiesta con il riscontro reale. Si usa il modello logico V0.16, con soglie RC assunte raggiunte, e si controlla la corrente del passo precedente. I 20 ms si riferiscono a RUN digitale. Forma, ampiezza e durata della corrente effettiva restano da misurare.

## Avvio

Confronto per singolo canale. Si mantengono le ipotesi energetiche V0.18, incluse capacità di ingresso 10,1 µF, rendimento 85%, reset 28 ms, prova iniziale 15 ms e linea attiva per 500 ms. Al calcolo di avvio si applicano 60 mW di base fino alla richiesta, rinviando il carico del driver. La variante boot30 ipotizza 30 mW durante il bilancio di avvio. In entrambi i casi si verifica separatamente il margine di riserva della V0.13 a pieno carico per 90 cicli. Si escludono i casi senza potenza a regime. Questo non dimostra l'effettiva disponibilità delle alimentazioni o la fattibilità dei 30 mW.

| A 24 V, 10 mA, risposta ipotizzata 1 ms | Primo fronte |
|---|---:|
| V0.18 con pausa già valida | 114,755 ms |
| V0.19 con pausa già valida | 103,029 ms |
| V0.19 con pausa già valida e boot30 | 100,865 ms |
| V0.19 da freddo, 60 mW | 338,029 ms |

La colonna con pausa valida è un confronto condizionale. Richiede che il circuito di riarmo sia rimasto alimentato e che siano già documentati almeno 250 ms di ARM basso prima della richiesta. La sola riserva di memoria non soddisfa questa condizione. In assenza di tale prova si usa il caso freddo. La pausa da freddo parte dopo reset e comprende i 15 ms di controllo iniziale. La precedente protezione di recupero termico da 30 s resta obbligatoria dopo uno sgancio. La matrice assume avvio pulito, sonde sane e consensi sintetici validi. Il limite di 100 ms è un riferimento interno.

## Risultati riproducibili

Eseguire `bash V0.19/check.sh` dalla radice con Python 3 e KiCad 10. Il comando confronta il CSV rigenerato ed esegue anche le regressioni V0.18. Ogni riga combina tensione, corrente disponibile ipotetica e ritardo di risposta. Le righe a 5 mA hanno tempi vuoti per potenza insufficiente. I dati non costituiscono un limite di prelievo autorizzato dal costruttore.

- Su 48 combinazioni, 32 hanno potenza positiva e una finestra RUN di 20 ms. Con pausa già valida 16 rientrano nei 100 ms a 60 mW, 18 nella variante boot30. Nessuna rientra da freddo.
- La sequenza digitale è verificata separatamente per risposte da 1 a 36 ms. Da 37 ms i cinque riscontri non entrano nella finestra di presa. Quattro prove di timeout impediscono RUN.
- 296 perturbazioni singole su 37 campioni coprono consenso, watchdog, stato hardware, corrente, ADC, ritardo, richiesta e disponibilità. Se manca la richiesta iniziale, le uscite restano spente e il successivo riscontro inatteso causa il blocco.
- 42 chiusure simulate della sessione lasciano il registro SQLite in stato non pulito. La prova non interrompe una vera scrittura in memoria fisica.

Restano aperti la verifica di un'alimentazione già disponibile dietro il paraurti a luci spente, il prelievo compatibile con la diagnostica OEM, la risposta del driver, il riconoscimento del fanale guasto, l'isolamento e le prove termiche. Nessun filo aggiuntivo dalla motrice.
