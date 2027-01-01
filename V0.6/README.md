# V0.6 · Sgancio termico elettronico a due NTC

Studio da banco per il ramo frecce V0.4. Sostituisce integralmente il modulo a relè V0.5. Nessun pulsante. Lasciare JP1 e JP2 assenti. Non fabbricare o installare. La V0.4 conserva F2 termico indipendente, ancora da dimensionare.

## Interfacce

- J61 riceve 5 V regolati di laboratorio sul pin 1 e massa comune alla V0.4 sul 2. La conversione protetta da 24 V resta da progettare. Non applicare 24 V a J61.
- J62.1 corrisponde a J4.1 (T_OUT), J62.2 a J4.2 (BR). La polarità conta per il diodo intrinseco di Q61. Nessun isolamento galvanico o blocco bidirezionale. Il percorso del fanale resta quello della V0.4.
- J63 espone in ordine CMD logico 5 V, GND, TEMP_OK, TQ e TR. Le ultime tre linee richiedono ingressi ad alta impedenza compatibili con le tensioni effettive. Non collegare direttamente alla logica 3,3 V della V0.4 senza verificare i livelli. CMD è il consenso del supervisore, distinto dagli impulsi di compensazione.
- RT61 misura Q1 e RT62 misura R12. Le NTC sono ipotesi da 10 kΩ a 25 °C, B3950. Verificare anche la temperatura di Q61, il fissaggio e l'isolamento elettrico.

## Funzionamento

U61 e U62 confrontano ciascuna misura con HOT e OPEN. Un ingresso fuori finestra porta TEMP_OK basso. Q62 e Q63 in serie richiedono sia TEMP_OK sia CMD per abbassare il gate del PMOS Q61. R69 ne richiama il gate alla sorgente. Questo schema non include memoria hardware dello sgancio. Se CMD rimane alto per guasto, al rientro nella finestra Q61 può riaccendersi. Serve un blocco indipendente con watchdog e memoria dell'evento prima di autorizzare il riavvio. Verificare anche oscillazioni vicino alla soglia, alimentazioni parziali, corto di Q61, ritorni di corrente e sensori distaccati ma elettricamente integri.

Il modello Python termica.py non pilota uscite. I consensi partono falsi. Richiede campioni validi distanti al massimo 1 s e 30 s continui sotto 50 °C per l'avvio. Sorveglianza da 50 °C e preallarme da 65 °C. L'intervento hardware prevale sul limite software di 75 °C. Solo con profilo e riavvio verificati ammette un recupero dopo altri 30 s sotto 50 °C. Secondo evento, dati invalidi o perdita dei consensi bloccano il modello. Registro e blocco sono in RAM. Mancano persistenza, firmware, LED, watchdog fisico, controllo all'accensione e gestione della manutenzione. Su un dispositivo reale la mancanza di campioni deve togliere il consenso anche se il software si ferma.

## Verifiche

Eseguire `bash V0.6/check.sh` dalla radice con KiCad 10.0.8, librerie standard e Python 3. Il generatore riusa V0.3/ksch.py. Il test confronta schema e BOM rigenerati, esegue ERC, controlla reti e interfaccia J4, valuta le soglie e prova il supervisore. Un'inversione simulata del pin S di Q61 su una copia XML è stata respinta.

| Verifica | Risultato |
|---|---|
| ERC | 0 errori e avvisi |
| Modello logico | 64 stati ideali |
| Supervisore | 8 test superati |
| Soglia calda | 256 combinazioni, 71,80–74,44 °C |
| Soglia fredda | 256 combinazioni, −26,48…−21,62 °C |

Calcolo statico per ciascuna soglia con resistenze ±0,1%, 5 V ±5%, R25 della NTC e B ±1%, offset ipotetico ±5 mV. Non è un intervallo garantito. Non comprende autoriscaldamento, deriva, corrente di bias, carico ADC, ritardo termico o dispersione reale della curva. Al freddo intenso la misura può apparire come circuito aperto. Verificare il campo di lavoro richiesto. Confrontare con [TI LM2903B-Q1](https://www.ti.com/lit/ds/symlink/lm2903b-q1.pdf) e con le schede dei componenti effettivamente selezionati.

## Prima di qualsiasi realizzazione

Selezionare MOSFET, zener, NTC e protezioni su dati reali. Confermare che la tensione bassa di U61/U62 tenga spento Q62 e che CMD assente non alimenti il circuito. Verificare SOA, guasti e transitori. Provare su carico fittizio le due rampe termiche separate, corto e apertura di ciascuna sonda, CMD bloccato, calo e ritorno alimentazione, tempo di arresto e corrente residua. Misurare i punti caldi nel contenitore definitivo. Nessuna prova fisica o simulazione dinamica è inclusa.
