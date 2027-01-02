# V0.22 · Conversione da AUX5 a 3,3 V e consumo del reset

**Solo studio per un canale.** Compensazione esclusa, J4 aperto, JP1, JP2 e F91–F97 assenti. Nessuna produzione o prova sul veicolo. Rimane il vincolo di utilizzare il cablaggio posteriore esistente. L'ingresso di U82 è AUX5, non la linea del rimorchio.

## Esito

| Pausa | V0.21 con conversione all'84% | V0.22 all'84% |
|---|---:|---:|
| Centrale | 30,20 mW | 25,88 mW |
| Stress | 43,35 mW | 38,62 mW |

L'obiettivo di 30 mW è rispettato solo nel profilo centrale. Il carico stimato a 3,3 V è circa 2,05 mA nel profilo centrale e 2,92 mA in stress. La figura 10 del [datasheet TI TPS62162-Q1](https://www.ti.com/lit/ds/symlink/tps62160-q1.pdf) suggerisce circa 84% a 5 V in ingresso e 2 mA a 25 °C. È una lettura grafica tipica. Gli scenari 80%, 84% e 90% includono la corrente propria del convertitore. Nessuna misura di rendimento a caldo.

## Pagine KiCad

Alimentazione sostituisce la pagina V0.9 per questo studio. Il TPS62162-Q1 fisso sostituisce il regolatore lineare U82. EN segue AUX5, FB e pad vanno a massa, PG rimane libero. Il monitoraggio 3V3 di U73 resta obbligatorio. Prelevare VOS dopo L221 sui condensatori di uscita. C84 da 10 µF locale, C83 da 4,7 µF sulla linea, L221 da 3,3 µH e C85/C86 da 22 µF ciascuno sono valori di studio. Verificare capacità effettiva sotto polarizzazione, corrente di saturazione, ritorni, dissipazione, anello di commutazione, rampa, ondulazione in modalità a basso carico e interferenza con ADC e comparatori. Il simbolo DSG è usato per la corrispondenza dei pin. Nessuna impronta qualificata. Il passante di alimentazione non deve creare un ponte sullo shunt del fanale.

Protezione sostituisce la pagina V0.21 a reti invariate. R163 e R173 passano da 10 a 47 kΩ ±1%. Le linee CLR_N e RST_B sono basse durante la pausa a regime. U154 diventa [SN74HCS74-Q1](https://www.ti.com/lit/ds/symlink/sn74hcs74-q1.pdf) con ingressi Schmitt e stessa funzione logica. Si mantengono U71, le due misure di corrente, la termica e i tempi di riarmo. Il modello usa 2 µA per U154 al posto degli 80 µA prudenziali precedenti. Sono valori statici di confronto con ingressi ai livelli di alimentazione. La differenza fra i limiti non è un risparmio misurato.

## Limiti del reset

reset.csv contiene 96 combinazioni di tensione, resistenza, corrente dispersa totale verso massa e capacità parassita. La soglia di salita di studio è 70% di AUX5, ricavata dai massimi tabulati a 4,5 e 6 V. Si stima la salita da zero dopo il rilascio delle uscite a drain aperto. A 4,75 V, 47,47 kΩ, 200 pF e 10 µA si ottengono 14,28 µs. A 35 µA nessun caso raggiunge la soglia ipotizzata. I 10 µA sono un'ipotesi. Verificare perdite aggregate delle uscite open drain, contaminazione, tempo di recupero rispetto a CLK e corrente degli ingressi durante la transizione. Le prove non dimostrano lo spegnimento entro un tempo garantito.

## Energia e verifica

Il simulatore importa V0.21 e V0.20. Aggiunge al consumo di base per tutto il periodo acceso le perdite stimate del driver J4 in conversione e addebita alla prima carica l'energia nominale di 14,7 µF a 5,25 V e 44 µF a 3,465 V, oltre al precedente costo fisso. Possibile doppio conteggio prudenziale se il costo fisso include già una parte delle capacità. La riserva da 12 a 6 V e il limitatore di corrente restano ipotesi esterne agli schemi. U81 è ereditato dalla V0.9. Le ipotesi di rendimento, corrente propria e capacità di avvio della V0.20 non sono convalidate per quel modulo.

Su 1.296 combinazioni, 512 superano il solo bilancio simulato. A 24 V, 10 mA, 500/500 ms, 680 µF e 84%, il margine di avvio è +6,73 mJ nel caso centrale e −1,87 mJ in stress. Nessuno dei sei tagli provati risolve quel caso di stress. Il primo lampeggio a freddo e il caso 250/750 ms con 680 µF a 24 V e 10 mA restano irrisolti. Non aumentare il prelievo dalla linea sulla base di questi calcoli.

Eseguire `bash V0.22/check.sh` dalla radice con KiCad 10 e Python 3. Confronta gli schemi, le BOM e i CSV, esegue ERC, controlla il convertitore, le sette derivazioni escluse e la corrispondenza delle reti di protezione, poi ripete le regressioni V0.21. Il prossimo collaudo utile è misurare su alimentazione limitata separata ingresso e uscita di U82 a 2–3 mA, durante la richiesta J4, al variare della temperatura e al ritorno della sorgente.
