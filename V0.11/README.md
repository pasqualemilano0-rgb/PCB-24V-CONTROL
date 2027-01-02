# V0.11 · Verifica del primo lampeggio

**Esito: compensazione OFF.** La variante verifica il tempo di reset, senza derogare al controllo termico. Nessuna prova fisica. Lasciare assenti JP1, JP2 e F91–F97. Non produrre o collegare al veicolo. Vincoli invariati: cablaggio posteriore esistente, niente batteria, niente nuovi fili dal trattore.

## Modifica elettrica

Questo schema sostituisce la pagina termica V0.7 nello studio. J61 riceve AUX5 e GND da J82, J72 misura il 3V3 di J83 e massa, tutti interni al modulo. U72 e U73 sono candidati TPS3808G50-Q1 e G33-Q1 in DBV, alimentati a 5 V con SENSE rispettivamente su 5 V e 3,3 V. MR alto, CT non connesso. R76 richiama a massa l'ingresso di misura scollegato. Le uscite open drain richiamano TEMP_OK basso tramite R77/R78 da 100 Ω. Verificare la tensione bassa effettiva sul gate di Q62 e sul reset di U71, le rampe lente, le alimentazioni parziali e i ritorni dal 3V3. Il piedino CT deve restare aperto anche nel layout. Rimangono da controllare le soglie in tolleranza, i fronti spuri e l'ordine di avvio.

## Bilancio dei tempi

Il [MCP120](https://ww1.microchip.com/downloads/en/DeviceDoc/11184d.pdf) della V0.7 specifica 150–700 ms tra riconoscimento della tensione e rilascio del reset. I [TPS3808-Q1, §7.6](https://www.ti.com/lit/ds/symlink/tps3808-q1.pdf) indicano 12–28 ms con CT aperto. I due ritardi decorrono in parallelo con inizio alla rispettiva soglia. Si assume nel modello che entrambe le linee siano pronte al tempo energetico della V0.10. Non è stato misurato lo sfasamento.

Confronto di 144 scenari sintetici. Il riferimento di 100 ms deriva dallo studio V0.2. Non è una soglia OEM verificata. Anche il ritardo minimo della V0.7 supera il riferimento. Con 28 ms ipotizzati nella V0.11, 120 scenari rientrano nel solo bilancio temporale di alimentazione e reset. A 24 V, 10 mA e 500/500 ms si stimano 25,336 + 28 = 53,336 ms. Non sono inclusi autotest, tempi di misura, carica reale, assestamento e controllo OEM. La riserva della V0.10 è ipotetica e non è montata nello schema V0.9.

Il controllo software V0.7 impone 30 s continuativi di osservazione sotto 50 °C. Nessuno scenario permette compensazione al primo impulso da freddo. La prova ripete anche 90 avvii per ciascuna durata 250, 500 e 750 ms con consensi sintetici favorevoli. Non scambiare l'esito dei test di blocco per compatibilità con un trattore. La persistenza della V0.7 blocca anche gli arresti inattesi. Non eliminare la protezione per adattarla al lampeggio.

## Verifiche e dati di banco

Eseguire `bash V0.11/check.sh` dalla radice con KiCad 10 e Python 3. Confronta BOM, schema e tempi rigenerati, esegue ERC, verifica le reti, le soglie termiche e le sequenze logiche. I test sintetici usano una cartella temporanea. Le versioni storiche restano disponibili per confronti.

Il file prove.csv contiene soltanto le intestazioni. Usare una copia per ogni abbinamento di trattore, centralina e modello di fanale. Servono sei righe, combinando SX e DX con sano, aperto e parziale. Registrare luce_ok ed errore_oem come 0/1 da verifiche indipendenti. impulso_nativo deve essere 0 accertato per questo studio. primo_ms è il tempo misurato per concludere la diagnosi del primo fronte, non il tempo di emissione di un impulso su un fanale guasto. prelievo_ma e limite_ma sono il massimo assorbimento aggiuntivo misurato e il limite specifico documentato. traccia indica il percorso relativo del CSV di misura. I dati OEM e fotometrici non si deducono dalla sola corrente.

`python3 V0.11/collaudo.py percorso/prove.csv` respinge serie incomplete, incongruenze, ritardi eccessivi e tracce mancanti. Verifica soltanto presenza e dimensione delle tracce, non interpreta le forme d'onda né autentica le misure. Un esito coerente richiede comunque revisione tecnica. Nessuna abilitazione automatica.

## Dipendenze fisiche

Confermare se esiste un positivo servizi autorizzato nel fascio posteriore a luci spente. Identificare cablaggio, masse, modello di fanale e diagnostica della motrice. Verificare prima se il fanale è già compatibile e se la compensazione serve. Prima di procedere con una scheda definitiva occorrono prove sul primo fronte, a regime, con emergenza e posizioni, a caldo e a freddo, in guasto, e verifica delle protezioni, dell'ambiente e della diagnostica. Nessun Gerber di produzione.
