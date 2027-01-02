# V0.17 · Contatto isolato e blocco persistente

**Studio respinto per l'alimentazione diretta nelle condizioni considerate.** Compensazione OFF. J4 aperto, JP1, JP2 e F91–F97 assenti. Nessuna produzione, nessun collegamento al veicolo. Vincolo invariato di alimentazione dal cablaggio posteriore esistente.

## Potenza per canale

Come riferimento dimensionale elettrico, [OMRON G7SA a quattro poli](https://www.ia.omron.com/products/family/386/specification.html) ha bobina 24 V, 15 mA, circa 360 mW. Non è stato scelto per l'installazione. La bobina richiederebbe una tensione regolata. Non assumere compatibilità con 18–32 V, ambiente del paraurti, frequenza di manovra o correnti di guasto.

Stima stazionaria in mW con ipotesi di studio V0.13 e rendimento assunto 85%. Margine = (V − 2) × (mA − 0,5) × 0,85 − 360 − 60 − 3,3²/1,33. Si adotta il consumo massimo nominale della rete di riscontro anche durante l'eccitazione. Esclusi spunto, perdite aggiuntive, nuovi stadi di controllo e secondo canale.

| V | 5 mA | 10 mA | 20 mA |
|---|---:|---:|---:|
| 18 | −366,99 | −298,99 | −162,99 |
| 24 | −344,04 | −250,54 | −63,54 |
| 28 | −328,74 | −218,24 | +2,76 |
| 32 | −313,44 | −185,94 | +69,06 |

I due margini positivi non dimostrano fattibilità. Mancano corrente autorizzata dalla diagnostica OEM, tempi di avvio, tenuta fra lampeggi e riserva utilizzabile. Non aumentare il prelievo per compensare il deficit. Valutare una soluzione a minore consumo o un positivo servizi già presente e autorizzato nel fascio posteriore.

## Schema funzionale del singolo canale

J171 rappresenta i due terminali del contatto NO verso J4 della V0.16. Il fanale resta sul percorso passivo. K171 usa un simbolo generico DPDT privo di impronta. I numeri sono funzionali. Occorre un contatto NC a guida forzata rispetto al NO, con isolamento documentato e corrente minima di commutazione compatibile con il riscontro. Un comune relè doppio non basta. J172 rappresenta la sorgente regolata interna ancora da progettare. Q171 e Q172 sono in serie, comandati da REQ e WD_OK. Il watchdog indipendente è un ingresso di studio. Il suo circuito resta da progettare. D171 può rallentare il rilascio, da misurare.

J173 porta VREF 3,3 V, massa, REQ, WD_OK e FB. Con R176 e R177 accanto al relè, FB/VREF nominale vale 0,248 a riposo e 0,571 con NC aperto. Il modello accetta 200–310 e 510–630 millesimi. Un corto a massa o un'interruzione del filo FB prima di R176 esce dalle finestre. Un guasto interno del NC può imitare uno stato valido. Il riscontro non dimostra la continuità del NO, né rileva un ponte esterno su J4. La saldatura durante la conduzione diventa osservabile al rilascio. Il blocco impedisce nuovi comandi. L'interruzione fisica con NO saldato dipende ancora da Q61 e Q151 funzionanti.

## Simulatore

Il modello offline campiona ogni millisecondo. Richiede cinque letture consecutive a riposo, cinque in presa e cinque al rilascio. Limiti di studio di 40 ms per transizione e 20 ms di consenso. Il consenso è una finestra logica da coordinare con ARM e CLK della V0.16. Nessun segnale pilota il veicolo. Il segnale zero è una conferma esterna di corrente nulla, ancora da implementare. L'uscita viene negata prima del rilascio normale. Nei guasti si revocano subito entrambi i comandi. I consensi precedenti, inclusi temperatura, diagnostica del fanale e pausa di riarmo, restano obbligatori e sono simulati come ingresso aggregato.

Il simulatore registra SESSIONE in SQLite prima di qualsiasi richiesta. Soltanto il rilascio confermato a corrente nulla ripristina PULITO. GUASTO, sessione interrotta o archivio illeggibile impediscono l'avvio. Non esiste riarmo automatico. I file temporanei nuovi sono riservati ai test. Occorre qualificare scrittura atomica, usura, alimentazione e procedura di manutenzione sulla memoria reale. Un arresto a ogni lampeggio durante una sessione bloccherebbe il sistema.

Eseguire `bash V0.17/check.sh` dalla radice con KiCad 10 e Python 3. Confronta schema, BOM e CSV, esegue ERC, controlla reti, 16 estremi resistivi, 13 sequenze, 37 riavvii con sessione interrotta e archivi assenti o corrotti. Ripete la suite V0.16. I 37 casi simulano la chiusura del processo tra campioni, senza interrompere una scrittura fisica. In prove.csv i tempi decorrono dall'inizio della sequenza. Il caso saldato in uso revoca il consenso a 30 ms, disattiva la bobina a 31 ms e registra il guasto a 72 ms.
