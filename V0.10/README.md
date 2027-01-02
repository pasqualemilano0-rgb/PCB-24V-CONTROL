# V0.10 · Freccia singola a luci spente

Studio di fattibilità per il montaggio a fine paraurti con i soli fili posteriori esistenti. Nessuna modifica elettrica alla V0.9. F91–F97 e JP1–JP2 restano assenti. Nessuna abilitazione della compensazione.

## Decisione

Separare il mantenimento dello stato a bassissimo consumo dall'elettronica di misura e di potenza. Alla scomparsa della linea portare le uscite a riposo e conservare solo lo stato. A ogni nuovo fronte richiedere misure valide, controllo dei guasti e consenso aggiornato. Dopo una sosta indefinita considerare la riserva scarica. Una memoria non volatile conserva i guasti, ma non alimenta il circuito.

**Blocco aperto sul primo lampeggio.** Il consenso V0.7 richiede 30 s continuativi e il suo archivio tratta un'interruzione improvvisa come guasto. Il modello non modifica queste regole. Neppure una riserva sufficiente per la pausa autorizza il primo impulso. Manca una gestione validata della perdita prevista di alimentazione, distinta da un guasto. Verificare anche la durata del reset U72 e l'autotest a ogni fronte.

## Risultati riproducibili

Eseguire `bash V0.10/check.sh` dalla radice con Python 3. Dieci test e confronto byte per byte con scenari.csv. I 144 casi combinano quattro tensioni (18/24/28/32 V), tre ipotetici limiti di prelievo (5/10/20 mA), tre coppie acceso/spento (250/750, 500/500, 750/250 ms) e quattro potenze in pausa (0,1/0,5/60/300 mW). Ogni caso che supera l'avvio è valutato per 90 cicli.

| Esito del bilancio | Casi |
|---|---:|
| Potenza o tempo insufficienti per avviare | 12 |
| Riserva esaurita | 88 |
| Energia sufficiente per conservare lo stato | 44 |

Nessuna percentuale di compatibilità è deducibile. A 24 V, 10 mA e 500/500 ms, la stima di avvio energetico è 25,34 ms. La riserva da 100 µF nominali ha 0,212 mJ utili a piena carica. A 0,1 mW supera la pausa, a 0,5 mW si esaurisce. Lo spunto, l'avvio del convertitore, il reset e la risposta OEM non sono stati misurati.

## Ipotesi verificabili

- Stadio ipotetico con prelievo limitato, caduta 2 V, corrente propria 0,5 mA, efficienza 75%, 60 mW attivi, 1 mJ di avvio e 15 ms di ritardo. Non è il modello del convertitore RECOM V0.9. La [scheda RECOM](https://recom-power.com/pdf/Innoline/R-78HB-0.5.pdf) riporta per la serie corrente a riposo a 48 V e carico minimo. Non presumere che soddisfi il bilancio a basso carico.
- Durante la fase attiva la potenza residua carica la riserva con efficienza 85%. La prima carica parte da zero, dopo una perdita di stato si assume scarica completa. In pausa si considera solo il consumo aggregato della sezione di mantenimento, incluse perdite e correnti parassite da misurare.
- La capacità efficace ipotizzata è il 70% di quella nominale. L'energia utile è ½ C (3,3² − 2,2²). La colonna min_uf è il limite teorico di sola autonomia, senza margine né vincolo di ricarica. La riserva è separata dai 3,3 V della V0.4. Nessun dimensionamento per la produzione.
- Il limite di prelievo è un parametro dello studio, non una soglia del trattore. Non è implementato dalla V0.9. La corrente di ricarica potrebbe interferire con la segnalazione di un fanale aperto.

## Prove necessarie prima dello schema successivo

Confermare sul cablaggio posteriore se esiste già un positivo servizi autorizzato anche a posizioni spente. In sua assenza acquisire su banco tensione e corrente del primo lampeggio dopo sosta, durata massima della pausa, corrente di diagnosi a luci spente, assorbimenti con fanale sano e guasto, spunto e tempi di reset. Escludere la compensazione per profili sconosciuti o con impulso nativo. Rifiutare qualsiasi configurazione che nasconda un guasto.
