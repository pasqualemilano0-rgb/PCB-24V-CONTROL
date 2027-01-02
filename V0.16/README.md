# V0.16 · Un impulso per finestra di consenso

**Solo simulazione.** Compensazione esclusa. Lasciare aperto J4 e assenti JP1, JP2 e F91–F97. Nessuna modifica al fascio posteriore, nessun filo aggiuntivo dalla motrice. Nessuna autorizzazione a produrre o collegare la scheda.

## Riproduzione del difetto

Nella V0.15, dopo il primo fronte di CLK, una sovracorrente azzera RUN. Se ARM resta alto, al cessare della sovracorrente un nuovo fronte può riattivare il carico. Il test esegue quella sequenza sul vecchio modello e la confronta con il nuovo.

Nella V0.16 U154A e U154B campionano lo stesso fronte. A acquisisce FREE, uscita complementare di B. B registra il consumo del consenso al primo fronte, anche se il primo tentativo viene negato quando B è già fuori reset. Il secondo fronte tronca un impulso eventualmente ancora attivo. Dopo lo sgancio non può avviarne un altro finché B rimane impostato. Il comando normale termina abbassando ARM. PERMIT, sovracorrente e timeout continuano ad azzerare A.

Con ARM basso, C161 si carica attraverso R166 con il carico R169 + R170. U161B tiene A in reset sopra LOW. A tensione maggiore, U161A azzera B sopra OC. Con ARM alto Q161 scarica C161 attraverso R167. B esce dal reset prima di A. La memoria dipende dalla carica del condensatore. Brevi pause separate da scariche incomplete possono sommarsi. Un generatore che alterna ARM e CLK con pause sufficienti può ripetere gli impulsi. Manca un blocco persistente per quel guasto.

## Tempi stimati

| Grandezza | Minimo | Massimo |
|---|---:|---:|
| Carica di C161 da zero alla soglia di riarmo | 74,93 ms | 89,48 ms |
| Carica dalla soglia LOW alla soglia di riarmo | 52,83 ms | 65,59 ms |
| Scarica da regime fino a LOW | 1,28 ms | 1,54 ms |

4.096 combinazioni di estremi. Alimentazione 4,75–5,25 V, resistenze del nuovo stadio ±1%, partitore OC ±0,1%, capacità ±5%, errori dei comparatori ±5 mV. Q161 ideale. Il calcolo non include perdite, corrente di bias, variazioni dinamiche di alimentazione, rimbalzi o propagazione. La soglia OC condivisa con U152 richiede una nuova misura sotto carico.

Per il solo banco virtuale mantenere CLK basso e ARM basso per 250 ms dopo alimentazione stabile e fra i tentativi, lasciando scaricare anche C151. Rispettare comunque tutti i consensi precedenti, inclusa l'osservazione termica. Attendere 5 ms dopo ARM alto prima del singolo fronte. Questi intervalli sono ipotesi di prova. Verificare su oscilloscopio WAIT2, RST_B, CLR_N, FREE, CLK e RUN, inclusi tempi di mantenimento fra le due sezioni, attraversamento delle soglie senza isteresi, sottotensione e avvio con ARM già alto. Lo stato iniziale di B prima della pausa non è garantito.

## Separazione del contatto

Usare Ramo e Protezione di questa versione insieme alla pagina Termica V0.11 nel modello. Le indicazioni J4 della vecchia pagina termica sono superate. Le etichette delle tre pagine restano locali.

| Interfaccia | Destinazione nel modello |
|---|---|
| J4.1 e J4.2 | Riservati ai due terminali del contatto esterno normalmente aperto |
| J5.1 | J62.1 della pagina termica |
| J62.2 | J151.1 della protezione |
| J151.2 | J5.2 del ramo |
| J152.3 | TEMP_OK da J63.3 |

J4 interrompe il percorso principale prima dei due interruttori elettronici. J5 è un'interfaccia interna. Il contatto esterno, la bobina, il pilotaggio e il riscontro di eventuale saldatura restano da progettare. Il ritorno comune esclude l'isolamento galvanico dell'intera centralina. La prova logica non misura isolamento fra bobina e contatto, distanze sul PCB, correnti inverse, diodi interni, guasti multipli o dispersioni. F1, F2, SOA dei MOSFET, consumo aggiornato e diagnostica OEM restano aperti.

## Ripetizione

Eseguire `bash V0.16/check.sh` dalla radice con KiCad 10, librerie di simboli e Python 3. Lo script confronta gli schemi e le distinte rigenerate, esegue ERC, esporta tre netlist, controlla sei manomissioni simulate e 128 combinazioni di F1, JP1, JP2, F2, J4, Q61 e Q151. Il modello segue solo la conduzione diretta del ramo, con R1 e R151 integri. Richiede il percorso verso il fanale in tutti i casi e verso Q2 solo con tutti i sette elementi conduttivi. Controlla 96 transizioni con B impostato e 1.000 fronti dopo lo sgancio, rigenera pausa.csv e richiama la suite V0.15. L'opzione --generate aggiorna i file derivati.
