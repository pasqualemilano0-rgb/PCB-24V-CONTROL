# V0.8 · Alimentazione ausiliaria da banco

Obiettivo del progetto multibrand: evitare falsi avvisi con fanali LED senza nascondere guasti reali. Lo studio di compensazione riguarda un solo indicatore di direzione. Non abilitare la compensazione con profilo sconosciuto o impulso nativo. Lasciare assenti JP1 e JP2. Nessun uso stradale, nessuna autorizzazione alla produzione.

## Scelta della sorgente

L'ingresso J81 richiede una linea ausiliaria distinta dalle linee luci, ipotesi da confermare sul cablaggio reale. Alimentare dal segnale della freccia sommerebbe il consumo della logica alla corrente vista dal trattore, anche a fanale guasto. Inoltre la logica perderebbe alimentazione nelle pause. Non collegare a EBS, CAN o linee di sicurezza. Se manca la linea ausiliaria, questa architettura va riesaminata. La massa è comune e le alimentazioni non sono isolate galvanicamente.

| Porta | Pin 1 | Pin 2 | Destinazione |
|---|---|---|---|
| J81 | AUX24 | GND | Alimentatore da laboratorio limitato in corrente |
| J82 | AUX5 | GND | V0.7 J61.1 e J61.2 |
| J83 | 3V3 | GND | V0.4 J3.1 e J3.2 |

Non mettere in parallelo altre sorgenti. I segnali tra domini 5 e 3,3 V richiedono una verifica separata. Inibire CMD e gli impulsi se manca una delle tensioni. La supervisione congiunta delle due linee e il comportamento durante accensione e arresto restano da realizzare e provare.

## Schema e limiti

F81 e D81 sono segnaposto per protezione di linea e blocco della polarità inversa. Selezionare potere di interruzione DC, corrente di spunto, tempi di apertura, tensione inversa, energia impulsiva e dissipazione dopo aver definito sorgente e cablaggio. D82 unidirezionale è rappresentato con il simbolo del diodo a valanga. Il limite di 53,3 V è specificato per una corrente di prova di 28,2 A. Non estrapolarlo a impulsi di energia o durata diverse. Un corto di D82 richiede coordinamento con F81. Nessuna protezione convalidata contro load dump, sovratensione continua o guasto interno dei regolatori. La protezione di J81 non protegge le linee dei fanali.

Componenti candidati da banco, senza footprint definitivo:
- [U81 RECOM R-78HB5.0-0.5](https://recom-power.com/en/products/switching-regulators/switching-regulators-sip/rec-p-R-78HB5.0-0.5.html), 9–72 V, 5 V, 0,5 A. Verificare derating, ripple, capacità, altezza e ritorno di corrente allo spegnimento.
- [U82 Microchip MCP1703A](https://www.microchip.com/en-us/product/MCP1703a), variante 3,3 V DB. Verificare pinout incluso tab, stabilità e temperatura di giunzione.
- [D82 Littelfuse SMCJ33A](https://www.littelfuse.com/~/media/electronics/datasheets/tvs_diodes/littelfuse_tvs_diode_smcj_datasheet.pdf.pdf).

## Verifica riproducibile

Eseguire `bash V0.8/check.sh` dalla radice con KiCad 10 e Python 3. Usa il generatore comune V0.3 e gli schemi V0.4 e V0.7. Confronta la BOM e lo schema rigenerati, esegue ERC e verifica le reti, le due interfacce e una mutazione intenzionale del pin D81.

I 16 casi statici assumono 1 V di caduta su D81, rendimento 80%, carico diretto a 5 V di 30 o 150 mA e carico a 3,3 V di 30 o 100 mA. Si trascura il consumo a riposo. A 24 V l'assorbimento stimato varia tra 16,3 e 67,9 mA nei quattro esempi. U82 dissipa nominalmente 0,051–0,170 W. Sono ipotesi, non misure né limiti garantiti. Mancano dimensionamento definitivo, prove termiche, transitori, EMC e conferma della diagnostica OEM.
