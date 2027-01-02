# V0.20 · Riserva fra lampeggi

**Solo modello energetico per un canale.** Compensazione esclusa, J4 aperto, JP1, JP2 e F91–F97 assenti. Nessuna modifica elettrica, fabbricazione o connessione al veicolo. L'unica fonte considerata è la linea posteriore intermittente. Nessun filo aggiuntivo dalla motrice.

## Risultato prioritario

A 24 V, con limite di prelievo ipotetico di 10 mA, periodi 500/500 ms, 60 mW di base e riserva da 12 a 6 V, il bilancio a regime perde 2,51 mJ per ciclo se anche la pausa assorbe 60 mW. Aumentare la sola capacità non recupera il deficit. Portando la pausa a 30 mW il saldo teorico prima della saturazione sale a +17,76 mJ per ciclo. Servono 20,84 mJ per coprire lo spegnimento, il salvataggio e il ritorno dell'alimentazione.

| Capacità nominale | Energia utile al 70% di capacità | Esito da riserva scarica |
|---|---:|---|
| 470 µF | 17,77 mJ | Insufficiente |
| 680 µF | 25,70 mJ | 89 intervalli coperti |
| 1.000 µF | 37,80 mJ | 89 intervalli coperti |
| 1.500 µF | 56,70 mJ | Prima carica insufficiente |

Il taglio da 680 µF è il primo da approfondire sul banco virtuale. Nella scansione a passi di 1 mW supera il caso centrale fino a 37 mW in pausa, contro 34 mW per 1.000 µF. Una capacità più grande richiede più energia per raggiungere la tensione minima. Nessun taglio provato copre 250/750 ms con lo stesso prelievo e carico. Il vecchio serbatoio da 100 µF per la sola memoria non alimenta il circuito di riarmo.

## Sequenza e limiti

Il primo periodo acceso serve esclusivamente a caricare la riserva. Il primo impulso a freddo rimane escluso. Il modello interrompe la sequenza alla prima discontinuità. Non accumula energia per più cicli dopo un fallimento. Per ogni periodo successivo richiede una pausa di almeno 250 ms, alimentazione continua delle protezioni e riscontro valido prima di riattivare la sequenza V0.19. Con risposta di 10 ms simula 15 ms di controllo e 19 ms fino al fronte, inclusi i 5 ms di preparazione. Il driver pesa sul bilancio per 40 ms. Il rilascio si conclude entro 69 ms dopo il ritorno della sorgente. A 24 V e 10 mA il fronte è stimato a 74,385 ms dalla riaccensione della linea. Il valore presuppone che il supervisore non si sia riavviato.

La perdita di tensione invalida il tempo acquisito. Se avviene a sessione aperta, il modello V0.19 lascia il blocco persistente. Se avviene a sessione chiusa, la pausa riparte da zero. Durante la fase buia il controllo del contatto non può dedurre lo stato da due tensioni nulle. Il bilancio assume una sessione chiusa prima dello spegnimento e una nuova verifica al ritorno della linea. Il limite di 100 ms è interno e non prova compatibilità OEM.

## Ipotesi da misurare

- Energia utile in mJ pari a capacità in µF × 0,70 × differenza dei quadrati delle tensioni / 2.000. Per la prima carica si parte da zero, includendo l'energia sotto la soglia minima.
- Prelievo e potenza del driver dalla V0.18. Conversione primaria e carica all'85% ciascuna, scarica all'80%, perdite aggiuntive 1 mW, salvataggio 30 µJ. La riserva alimenta il carico anche durante la ricarica dell'ingresso da 10,1 µF e i 15 ms di avvio del convertitore. La V0.20 assume ripartizione ideale della potenza residua con priorità alle protezioni.
- I soli partitori R154–157, R166/169/170, R171–172, R61–64 e le due reti NTC a 25 °C assorbono circa 8,73 mW nominali a 5 V con ARM basso. Mancano i consumi effettivi degli integrati, dei richiami, del watchdog e della memoria. I 30 mW sono un obiettivo da verificare mantenendo attive tutte le protezioni.
- Gli intervalli 12–6 e 3,3–2,2 V riguardano il serbatoio ipotetico. Occorre progettare conversione regolata, limitazione della carica, isolamento dai ritorni e segnalazione della perdita di alimentazione. Non applicare queste tensioni direttamente alla logica. Restano da verificare ESR, temperatura, dispersioni, spunti, doppio canale e corrente ammessa dalla motrice.

## Riproduzione

Eseguire `bash V0.20/check.sh` dalla radice con Python 3 e KiCad 10. Lo script confronta i CSV rigenerati e ripete le regressioni precedenti. La matrice contiene 2.376 combinazioni e 242 esiti candidati, con più capacità per lo stesso scenario. La sintesi raccoglie i tagli possibili per 216 gruppi. min_uF indica il limite teorico di sola scarica. primo_ms è un tempo ipotetico a riserva valida, anche nelle righe poi escluse. Le prove includono 90 perdite di continuità iniettate nel bilancio e 55 interruzioni durante la sequenza logica. Nessuna prova fisica.
