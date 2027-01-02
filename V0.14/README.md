# V0.14 · Guasti elettrici e inerzia termica

Eseguire `bash V0.14/check.sh` dalla radice con Python 3. Lo script rilancia 22 test per le tre fasi e confronta i due CSV con la rigenerazione. Tutti gli ingressi sono sintetici. Nessun comando al veicolo. JP1, JP2 e F91–F97 restano assenti. Nessuna modifica di produzione.

## Esiti

59 iniezioni sul modello V0.12 prima, durante e dopo il test iniziale. I casi comprendono perdita dei consensi, NTC aperta o in corto, surriscaldamento su entrambi i punti, reset e campione in ritardo. In 51 casi il modello si blocca e in 8 passa al recupero senza consenso immediato. Si simulano i segnali già rilevati, non il successo fisico del rilevamento.

256 casi termici sulla resistenza R12. Quattro tensioni, due temperature ambiente, due resistenze termiche, due costanti di tempo della sonda e due soglie. Per ogni combinazione si confrontano quattro ipotesi.

| Condizione | Risultato in 64 casi |
|---|---|
| Impulsi nominali di studio | Nessuno sgancio nei 60 s simulati, massimo 58,67 °C |
| Conduzione continua interrompibile | 64 sganci, picco fino a 125,01 °C con sonda lenta |
| Corto con nessuna interruzione efficace | Tutti raggiungono il limite numerico di 150 °C |
| Interruzione ideale dopo 30 ms | Aumento entro 1,01 °C nel modello di R12 |

Il confronto a 30 ms è un'ipotesi di sensibilità, non una temporizzazione di progetto, un fusibile selezionato o una protezione già installata. Il limite di 150 °C arresta il calcolo e non è una temperatura ammessa.

## Campo del modello

R12 da 15 Ω e shunt da 0,22 Ω, alimentazione ideale. Per la conduzione continua si assume la perdita di regolazione e si usa V/15,22 Ω. Gli impulsi seguono l'ipotesi V0.2 per 20 ms ogni 500 ms. Integrazione a 5 ms, capacità termica equivalente ipotizzata 2 J/K, resistenza termica 10 o 30 K/W e ritardo della sonda 0,1 o 2 s. Temperatura iniziale pari all'ambiente. Il modello non copre il die dei MOSFET, la SOA, la temperatura interna del resistore, gli altri canali, la deriva o lo stato stazionario dopo 60 s. Non è una simulazione SPICE.

## Decisione

Non autorizzare il prototipo di potenza. Prima servono una protezione indipendente dalla sola sonda e dal comando, la verifica delle curve reali di F1/F2 e dei MOSFET, misure di energia e temperatura e la verifica della diagnostica OEM con fanale sano, aperto e parzialmente guasto. Il modello non dimostra l'avvio al primo lampeggio. Mantenere separato il percorso del fanale.
