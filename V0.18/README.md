# V0.18 · Alternativa a basso consumo per J4

**Esito di studio. Compensazione esclusa.** Nessun filo aggiuntivo dalla motrice. J4 aperto, JP1, JP2 e F91–F97 assenti. Nessuna fabbricazione o connessione al veicolo. Le versioni storiche restano disponibili.

## Bilancio per canale

| Verifica | Esito |
|---|---|
| Margine di potenza positivo con bobina V0.17 | 2 su 12 |
| Margine positivo con driver fotovoltaico | 8 su 12 |
| Solo avvio e riserva V0.13 entro i limiti | 6 su 12 |
| Primo fronte entro 100 ms con sequenza completa a caldo | 15 su 32 combinazioni con potenza positiva |
| Impulso completo di 20 ms con le temporizzazioni attuali | Nessuno |

A 24 V e 10 mA il margine passa da −250,54 a +61,08 mW. La stima energetica di avvio è 99,755 ms. Nel caso favorevole di risposta in 1 ms, il primo fronte arriva a 114,755 ms. La soglia di 100 ms è un riferimento interno. Non è un requisito OEM misurato.

Il modello mantiene la caduta di 2 V, corrente propria di 0,5 mA, rendimento 85% e 60 mW di base della V0.17. Per il nuovo stadio usa 3,465 V, VF ipotizzata 1,3 V, R181 e resistenze di comando al limite inferiore. Considera i due partitori e R193 come prelievo diretto dalla linea, anche in avvio. Il limite minimo in prove.csv è di equilibrio statico, non una corrente autorizzata. La V0.13 viene richiamata con rendimento 85%, 500 ms acceso e 500 ms spento, 90 cicli, pausa 0,1 mW e riserva ipotetica. Non sono dimostrati i consumi reali di MCU, watchdog, ADC, convertitore, canali simultanei e protezioni. La riserva mantiene lo stato e non garantisce continuità del consenso.

## Stadio di studio

J183 rappresenta J4.1 e J4.2 rispettivamente su A e B. J181 espone 3V3, GND, REQ, WD_OK, ADC_A e ADC_B. J182 è un'interfaccia interna per il [Vishay VOMDA1271](https://www.vishay.com/docs/80316/vomda1271.pdf) rappresentato esternamente al foglio. Non è presente un componente montabile nella BOM. A 10 mA il costruttore indica tipicamente 8,5 V a vuoto e 15 µA in corto. Non sono valori simultanei. Verificare corrente LED agli estremi, carica di entrambi i gate, perdite, resistenza da 10 MΩ, intervento allo spegnimento, transitori, SOA e dissipazione. Q181 e Q182 sono NMOS contrapposti a source comune. Q183 e Q184 richiedono entrambi i comandi per accendere il LED. Il watchdog indipendente è ancora da realizzare.

Il driver isola il comando. I partitori diagnostici hanno massa comune e la variante non fornisce il contatto meccanico isolato a guida forzata della V0.17. A e B vengono ricostruite con fattore 21. Si richiede A tra 16 e 34 V. B sotto o pari al 10% di A rappresenta riposo e dal 90 al 110% rappresenta conduzione plausibile. Le altre letture bloccano. I codici 248 e 570 sono soltanto un adattamento al simulatore V0.17. Una tensione plausibile non prova l'assenza di guasto. Restano da verificare ADC bloccato, ritorni di corrente, dispersioni, corti singoli dei MOSFET, scarica capacitiva di B e protezione degli ingressi spenti. Se la linea sparisce durante il controllo di rilascio, il blocco persistente può impedire il lampeggio successivo.

## Integrazione e limite temporale

La prova sintetica avvia la richiesta al millisecondo 5 e la revoca al 30. Assume risposta dopo 1, 3, 5 o 10 ms, cinque letture coerenti e 5 ms fra ARM e CLK. Usa la logica V0.16 con pausa già qualificata e consensi termici validi. A freddo la pausa iniziale di 250 ms proposta in V0.16 da sola supera il riferimento di 100 ms. La finestra disponibile per RUN è rispettivamente 15, 13, 11 o 6 ms. Anche ritardando la revoca, la finestra ATTIVO di 20 ms della V0.17 comprende i 5 ms di preparazione. Occorre separare preparazione e impulso nel supervisore e validare il limite indipendente prima di qualsiasi modifica alla durata. Nessuna protezione è stata allentata.

Eseguire `bash V0.18/check.sh` dalla radice con KiCad 10 e Python 3. Controlla schema, BOM, reti, 64 combinazioni di partitori, letture invalide, ciclo regolare, sei anomalie con blocco al riavvio e riproducibilità dei CSV. Ripete le prove V0.17. Le simulazioni non inviano comandi fisici.
