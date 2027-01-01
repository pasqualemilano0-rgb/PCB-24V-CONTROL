# LTS LED CONTROL 24V Multibrand — V0.2 — Relazione GO/NO-GO

27/12/2026. **Progetto da banco: nessuna scheda fabbricata, nessuna misura reale, nessun uso stradale.**

## Decisione

| Voce | Esito | Motivo |
|---|---|---|
| Prototipo di misura a 1 canale (progetto) | **GO** alla revisione umana | ERC 0, DRC 0, 0 connessioni mancanti, 0 differenze schema/PCB |
| Compensazione a impulso, solo frecce | **GO solo allo studio** | Funziona in simulazione; mancano misure e componenti di potenza |
| Compensazione su fanali con impulso ISO già integrato | **NO-GO** | Maschererebbe un guasto reale (dimostrato in simulazione) |
| Carico continuo tipo lampada (stop, posizioni, retro, nebbia) | **NO-GO** | Calore incompatibile con il box; ISO 13207-1 non copre queste funzioni |
| Estensione a 7 canali | **NO-GO ora** | Mancano misure su fanali e dati OEM. `V0.1/PCB/Concept_Multicanale` resta invariato |
| Produzione, installazione, dichiarazioni IP o omologazione | **NO-GO** | Nessun collaudo |

## 1. Cosa richiede ISO 13207-1:2012
Letta nell'anteprima pubblica [S1]; acquistare la norma prima di congelare il progetto. Vale **solo per gli indicatori di direzione**.

| Parametro | Valore |
|---|---|
| Impulso di corrente | 0,857 A a 18 V → 1,094 A a 32 V, ±6 % |
| Finestra nominale | 100–120 ms dall'accensione (limiti 95–125 ms) |
| Corrente lampada, guasto / sana | < 30 mA / > 60 mA a 24 V |
| Rilevamento rimorchio | 820 Ω verso massa per U < 10 V, scollegati sopra 10 V |
| Indicatori per circuito di misura | massimo 4 |

La lampada **non** deve generare l'impulso se non rispetta più la fotometria. Un modulo esterno misura la corrente, non la luce: non può garantire questo requisito da solo.

Da chiarire sulla norma completa: qui la fig. 3 è interpretata come corrente del solo impulso, sommata a quella della lampada.

## 2. Diagnostica OEM e prodotti esistenti
- Alcuni fanali 24 V hanno già l'impulso: HELLA [S2] e Aspöck EcoLED III [S3]. Per la diagnostica frecce ISO non serve compensazione.
- Il controllo a freddo (lampada spenta) è un caso distinto; HELLA usa un dispositivo dedicato che memorizza l'ultimo stato [S4]. Questo progetto **non** lo copre.
- Aspöck LCG1-V2 simula 21 W: 877 g di alluminio, superficie fino a 100 °C, compatibile solo con fanali Aspöck [S5]. Conferma che carico continuo e "universale" non sono realistici in questo box.
- Soglie di Scania, Volvo, DAF, MAN, Mercedes, Iveco, Renault: **non trovate in fonti pubbliche**. Non sono state stimate.

## 3. Prototipo di misura (`Banco_1CH`)
PCB 80×50 mm, 2 strati, fori 70×40 mm. Quattro strati non sono necessari. Rispetto alla V0.1 (60×40, non instradata) ha: routing completo, collegamento Kelvin, fusibile, TVS, seconda portata, misura di tensione.

| Uscita J3 | Scala | Campo | Uso |
|---|---|---|---|
| I | 1 V/A | 10 mA – 3 A | impulso ISO, lampada di riferimento |
| I_L | 10 V/A | 1 – 300 mA | soglie 30/60 mA, posizioni |
| U | ×0,0637 | fino a 32 V (2,04 V) | dipendenza dell'impulso dalla tensione |

- Errore stimato senza taratura: circa ±1 mA a 30 mA, ±1,3 mA a 60 mA, ±1,3 % a 1 A (shunt 1 %, guadagno 0,2 %, offset 25 µV [S6]). J4 permette di tarare lo shunt.
- Shunt a 2 A: 0,1 V e 0,2 W. Non misura le correnti di controllo a freddo sotto 1 mA.
- Limite 2 A impostato sull'alimentatore. Con polarità invertita D1 conduce, quindi il limite è obbligatorio.

## 4. Compensazione controllata (`Compensazione_Studio`)
Percorso luce solo rame e shunt: se l'elettronica si guasta la lampada resta alimentata, e se lo shunt si apre il trattore vede il guasto. L'impulso è un ramo **in parallelo**, comandato solo se la corrente del **solo fanale** è nella finestra del profilo.

**Blocco hardware aperto. Non abilitare la compensazione.** Con R4 assente, R3 porta TH_LO a 3,3 V. Per LM2903B-Q1 a 3,3 V il limite superiore di modo comune vale 1,8 V a 25 °C e 1,3 V sull’intero intervallo termico [S8]. Il superamento su un ingresso da solo non dimostra un falso impulso. Occorre verificare la coppia di ingressi anche quando I_LAMP sale o satura. La simulazione usa R4 da 6,04 kΩ e una finestra ideale. Non prova lo stato OFF con R4 assente. Il PDF storico dello schema riporta ancora la vecchia indicazione, superata da questa revisione.

Per chiudere il punto, prevedere un’interruzione fisica del ramo di compensazione per il profilo OFF e verificare assenza di corrente aggiuntiva con comandi attivi, alimentazione in salita e discesa, fanale aperto e sensore saturo. Mantenere separato il percorso del fanale. Registrare corrente di ramo, I_LAMP, TH_LO, TH_HI e INH_N. Nessuna di queste prove è stata eseguita.

Verifica CAD con KiCad 10 e librerie standard configurate, dalla radice del repository:

```bash
bash V0.2/tools/check_pcb.sh V0.2/Banco_1CH LTS_LED_Banco
```

Il comando aggiorna DRC.rpt e restituisce un codice diverso da zero anche per difformità schema/PCB. Il superamento del controllo CAD non convalida la diagnostica.

Risultati ngspice (modelli comportamentali, lampada ipotizzata a 0,3 A costanti):

| Caso | Risultato |
|---|---|
| Lampada sana, 18/24/28/32 V | impulso 100–120 ms, errore ≤ 0,1 % sul nominale |
| Lampada aperta, a 0,2 A o a 0,6 A | nessun impulso: guasto visibile |
| 3,3 V assente | nessun impulso, lampada accesa |
| Controllo bloccato ON | stop hardware entro 76 ms; con lampada aperta nessun impulso |
| Q1 **oppure** Q2 in corto, lampada aperta | nessun impulso |
| Q2 in corto **e** controllo che comanda, lampada aperta | **impulso falso** (doppio guasto) |
| Q1 **e** Q2 in corto | 1,56 A continui finché F1 non apre |
| Lampada ISO nativa, guasta ma ancora a 0,3 A | **impulso falso: guasto mascherato** |

Conseguenze:
1. Profilo OFF obbligatorio per ogni fanale con impulso nativo o sconosciuto.
2. A ogni avvio il controllo deve provare Q1 e Q2 separatamente (nodo ND_MON) e bloccarsi se uno è in corto.
3. F1 va scelto per reggere gli impulsi ripetuti (circa 0,024 A²s ciascuno) e aprire a 1,2–2,1 A. Nessun codice è stato ancora verificato.
4. Se la corrente della lampada varia con la tensione più di quanto cala per un guasto parziale, la finestra non distingue il guasto e quel fanale è NO-GO.
5. L'alimentazione del modulo non è definita. Se presa dalla linea freccia, il suo consumo deve lasciare il totale sotto 30 mA a lampada guasta.

## 5. Calore

| Soluzione | Potenza media | Box in plastica |
|---|---|---|
| Impulso, 1 canale a 32 V, 2 Hz | 1,4 W | da verificare |
| Emergenza, 2 canali, caso peggiore | 2,8 W | da verificare, circa +10 °C stimati |
| Carico continuo, 1 sola funzione (21 W − 3 W) | 18 W | circa +60 °C stimati: NO-GO |

Stima con circa 0,028 m² di superficie e 10 W/m²K, senza sole né punti caldi.

## 6. Protezioni ed EMC
- SMBJ33A basta per il banco, **non per il veicolo**: il load dump 24 V non soppresso arriva a 151–202 V con 1–8 Ω per 100–350 ms [S7]. Servono TVS di energia adeguata o stadio di blocco; INA240 sopporta al massimo 90 V di modo comune.
- Impulsi ISO 7637-2, ESD, emissioni (UN R10) e prove ISO 16750: non simulati né provati.
- Corto sul fanale: lo shunt non limita la corrente; restano le protezioni del trattore.
- Il partitore U (107 kΩ) è molto sopra gli 820 Ω del rilevamento rimorchio; l'interferenza va comunque misurata.

## 7. Box V0.1 e connettori
Verifica con gli STL originali, non modificati:
- interferenza geometrica **zero**; margine circa 3,1 mm sotto il coperchio e sotto la scheda; 5 mm sui lati corti;
- manca il modello 3D di F1 nella libreria KiCad: non è incluso nel controllo;
- il box **non ha passaggi per i cavi**: chiuso non è utilizzabile e nessuna tenuta è dimostrata.

Per 7 ingressi, 7 uscite e masse servono almeno 16 contatti. Candidato: TE AMPSEAL 23 poli da PCB, largo circa 61 mm. Le profondità riportate dai distributori sono discordanti (32–38 mm): verificare il disegno TE. Occuperebbe gran parte di una scheda da 80×50 mm, quindi il formato a 7 canali **non è confermato**.

## 8. Dati necessari per il prossimo GO
1. Misure con `Banco_1CH` a 18, 24, 28 e 32 V, da freddo e a regime, su fanali **smontati**: corrente, impulso nativo sì/no, guasto aperto e parziale.
2. Una lampada a filamento 21 W 24 V come riferimento.
3. Documentazione OEM o misura autorizzata per ogni trattore: soglie, controllo a freddo, rilevamento rimorchio.
4. Schema reale del rimorchio, connettore e modelli dei fanali.
5. Norma ISO 13207-1 completa e parere di un tecnico omologatore su UN R48 e R10.

**Criterio:** l'estensione a 7 canali si riapre solo se almeno un abbinamento fanale/trattore ha bisogno della compensazione **e** ogni suo guasto provato resta segnalato.

## Fonti
- [S1] ISO 13207-1:2012, anteprima: https://cdn.standards.iteh.ai/samples/53505/be22f2673a584db292c798955e76e176/ISO-13207-1-2012.pdf
- [S2] HELLA, fanale rimorchio: https://www.hella.com/resources-soe/assets/documents/Kurz-Info-New-Trailer-Rear-Combination-Lamp-FORVIA-HELLA-EN.pdf
- [S3] Aspöck EcoLED III: https://www.aspoeck.com/aspoeck/downloads/product/product-information/2026/ASP_EcoLED_III_product_information_V4_2606.pdf
- [S4] HELLA, controllo a freddo: https://www.hella.com/resources-soe/assets/documents/2127_ki_simulation_unit_cold_check_forvia_hella_en.pdf
- [S5] Aspöck LCG1-V2: https://aspoeck.com/aspoeck/products/product-informations/product-information-lcg1---v2_.pdf
- [S6] TI INA240-Q1: https://www.ti.com/lit/ds/symlink/ina240-q1.pdf
- [S7] TI, load dump (letto solo come estratto di ricerca): https://ti.com/document-viewer/lit/html/SNOAAA1

- [S8] Texas Instruments, LM2903B-Q1, §2.9, VCM: https://www.ti.com/lit/ds/symlink/lm2903b-q1.pdf
