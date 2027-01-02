# V0.21 · Consumo durante la pausa della freccia

**Studio per un canale.** Compensazione esclusa. JP1, JP2 e F91–F97 assenti, J4 aperto. Nessuna prova fisica, produzione o installazione. Si mantiene il vincolo dei soli cavi posteriori. Nessun filo aggiuntivo dalla motrice.

## Risultato

| Potenza stimata in pausa | Centrale | Stress |
|---|---:|---:|
| Schemi precedenti con regolatore lineare | 51,55 mW | 79,86 mW |
| V0.21 con regolatore lineare | 32,40 mW | 46,64 mW |
| V0.21 prima delle perdite di conversione a 3,3 V | 28,91 mW | 41,43 mW |
| V0.21 con conversione a 3,3 V al 90% | 29,67 mW | 42,55 mW |

La proposta di alimentazione mantiene AUX5 e sostituisce la funzione del regolatore lineare U82 con conversione a commutazione da 5 a 3,3 V. L'alimentatore resta un modello. La pagina V0.9 non è stata modificata. Il carico stimato a 3,3 V è 6,77 mW, circa 2,05 mA. Il rendimento effettivo minimo per il profilo centrale è 86,164%, inclusa la corrente propria. Al 90% restano appena 0,335 mW. Nel profilo di stress neanche la conversione ideale consente 30 mW. Non scegliere il convertitore in base al solo rendimento di picco.

## Modifiche elettriche

Tre schemi KiCad con reti invariate rispetto a Termica V0.11, Ramo e Protezione V0.16. Resta valida la concatenazione J4/J5 della V0.16. La variante usa sei TLV9022-Q1 a drain aperto. Il simbolo grafico LM2903 è mantenuto per la corrispondenza dei pin funzionali. Verificare package, soglie, accumulo dei ritardi, avvio, uscite con alimentazione parziale e compatibilità elettrica prima del layout. Nessuna impronta qualificata. Le due misure di corrente, la termica e i reset rimangono alimentati.

Aumentate le resistenze dei partitori di soglia R3–R6, R61/R62 e R154–R157 preservando i rapporti nominali. R7 passa a 47 kΩ. R163 e R173 restano a 10 kΩ per evitare di rallentare il rilascio del reset. A regime, con ARM basso, i due richiami assorbono insieme circa 5 mW. Le sonde e R65–R68 passano a 33 kΩ. Il rapporto con la NTC resta invariato a parità di B e temperatura. La soglia OPEN mantiene i valori originali R63/R64.

Su 512 estremi per soglia e livello di dispersione, la soglia calda risulta 72,00–74,23 °C senza dispersioni e 71,93–74,30 °C a ±250 nA. Il calcolo usa ±5% di alimentazione, ±0,1% sulle resistenze, ±1% su B e R25 della sonda e ±2 mV di offset. La corrente parassita è iniettata nel solo nodo di misura. A ±500 nA alcuni estremi non garantiscono la diagnosi di sonda aperta. Verificare umidità, contaminazione, cablaggio, filtro e acquisizione ADC. Le prove statiche non includono la dispersione dei riferimenti, isteresi, tempi di risposta o inerzia termica.

## Modello e limiti

bilancio.csv confronta otto combinazioni. Il profilo centrale usa 5 e 3,3 V, sonde a 25 °C, riferimenti nominali e 3 mW ipotetici per logica, memoria e watchdog. Stress usa tensioni +5%, il limite resistivo per sonde calde e 5 mW per logica. I richiami sono modellati in pausa a regime, con TEMP_OK e ARMED alti. Il profilo di stress è un confronto di sensibilità con condizioni miste, non un massimo garantito. Mancano misure di corrente dei pin, spunti, tolleranze complete, consumi dinamici e funzionamento simultaneo dei canali.

conversione.csv varia il rendimento. Il modello lineare trascura la corrente propria del regolatore. intervalli.csv confronta 360 casi con le due alimentazioni ideali a valle della riserva. Continua a valere il rendimento di scarica dell'80% della V0.20. I casi precedenti superiori alla base attiva di 60 mW vengono esclusi dal calcolo della riserva. A 24 V, 10 mA e 500/500 ms, 680 µF superano il bilancio centrale anche al 90% di conversione, ma falliscono in stress. Senza perdite aggiuntive, nella scansione 300–1599 µF, il profilo centrale accetta 532–1322 µF e quello di stress nessun taglio. CANDIDATO indica solo l'esito energetico V0.20. Restano irrisolti il primo impulso da freddo e il caso 250/750 ms a 24 V, 10 mA con 680 µF.

## Riferimenti per il calcolo

- [LM2903B-Q1](https://www.ti.com/lit/ds/symlink/lm2903b-q1.pdf) e [TLV9022-Q1](https://www.ti.com/lit/ds/symlink/tlv9022-q1.pdf) — 400 µA tipici per doppio comparatore precedente e 16 µA per canale nuovo. Stress rispettivamente 800 µA per coppia come confronto a 36 V e 35 µA per canale.
- [INA240-Q1](https://www.ti.com/lit/ds/symlink/ina240-q1.pdf) — 1,8 mA tipici e 2,6 mA per lo scenario fino a 125 °C.
- [TLV9001](https://www.ti.com/lit/ds/symlink/tlv9001.pdf) — 60 e 85 µA.
- [SN74HC74-Q1](https://www.ti.com/lit/ds/symlink/sn74hc74-q1.pdf) — 80 µA per integrato come stima cautelativa statica a partire dal dato a 6 V.
- [TPS3808-Q1](https://www.ti.com/lit/ds/symlink/tps3808-q1.pdf) — stima di 6 µA più 1,7 µA per SENSE per integrato.

Eseguire `bash V0.21/check.sh` dalla radice con KiCad 10 e Python 3. Rigenera schemi, BOM e CSV, esegue ERC, confronta le reti, prova le soglie e richiama le regressioni V0.20. Il passo successivo è misurare i due rami di alimentazione separatamente e verificare la diagnosi NTC prima di congelare lo schema.
