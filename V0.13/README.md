# V0.13 · Bilancio dinamico della variante a basso consumo

Dalla cartella V0.13 eseguire `python3 -m unittest -v test_consumo` e `python3 consumo.py`. Il simulatore importa V0.10 e V0.12. Nessuna modifica elettrica o autorizzazione di montaggio.

Ipotesi di studio: prelievo limitato 5, 10 o 20 mA, caduta 2 V, corrente propria 0,5 mA. Il prelievo ammissibile è ignoto. Prima si caricano C81+C82 (10,1 µF nominali) con convertitore ipotizzato spento, poi si sommano avvio V0.10, reset da 28 ms della V0.11 e prova sintetica V0.12. Il limite di 100 ms è interno al progetto. Il convertitore e il limitatore ipotizzati non sono convalidati né è garantita la sequenza di carica. Le capacità interne del convertitore, lo spunto delle uscite e le latenze reali richiedono misure.

La carica della riserva separata inizia dopo l'avvio energetico e può sovrapporsi a reset e test. Si ipotizzano 100 µF nominali al 70%, 3,3–2,2 V, rendimento di carica 85%, 30 µJ per salvataggio e 90 cicli da riserva scarica. Il margine riportato è il minimo fino alla prima perdita o a fine prova. La riserva conserva solo lo stato. Non sostituisce la memoria permanente né garantisce l'arresto ordinato.

| Potenza attiva | Potenza insufficiente | Fuori tempo | Riserva persa dopo verifica tempi | Candidati |
|---|---:|---:|---:|---:|
| 60 mW | 12 | 36 | 64 | 32 |
| 30 mW | 0 | 48 | 64 | 32 |

Le righe sono due varianti degli stessi 144 scenari. Tutti i candidati richiedono la pausa da 0,1 mW nella griglia provata. A 24 V e 10 mA con 500 ms acceso e 500 ms spento, 60 mW attivi e 0,1 mW in pausa si stimano 91,725 ms e 0,13175 mJ residui sopra la soglia. Con 15 µF di ingresso il tempo sale a 103,073 ms. Prima di scegliere i componenti misurare la capacità effettiva, la rampa di corrente, la potenza di mantenimento e il limite diagnostico OEM. Non ridurre i condensatori dello schema sulla sola base di questi calcoli.
