# LTS LED Control 24 V · V0.4

Studio a un canale per indicatori di direzione. Non fabbricare o installare. JP1 e JP2 restano assenti, J4 aperto. Nessun profilo abilitato.

## Percorsi

- J1 → R1 → J2 alimenta il fanale. Un guasto aperto di R1 può spegnerlo. D1 è direttamente sulla linea, quindi un suo corto resta un rischio.
- CH_IN → F1 → JP1 → JP2 → F2 → J4 → Q2 → R12 → Q1 → R13 → massa è il percorso di potenza della compensazione. F2 rappresenta un fusibile termico monouso. J4 porta la corrente del ramo attraverso un contatto esterno normalmente aperto. Non è un ingresso logico. La bobina, il comando, il feedback e il watchdog indipendente restano da progettare. Un contatto saldato non può essere aperto dal software.
- La misura e R18 restano collegati. Le prove logiche non dimostrano assorbimento nullo, tempi di intervento o isolamento elettrico.
- J3.5 misura I_LAMP. Il partitore carica R2 e porta la scala nominale a 2,5 × 37/38 = 2,434 V/A con lettura ad alta impedenza. U2 riceve 2,5 × 10/38 = 0,658 V/A. Non riutilizzare la vecchia taratura.

## Verifiche ripetibili

Da questa directory eseguire `bash check.sh` con Python 3, KiCad 10, librerie standard in /usr/share/kicad e tabelle configurate. Il generatore riusa ../V0.3/ksch.py. La verifica confronta lo schema rigenerato e la BOM, esegue ERC, esporta una netlist temporanea e lancia i test. Eventuali differenze di versione delle librerie possono cambiare il confronto byte per byte.

| Controllo | Risultato |
|---|---|
| KiCad 10.0.8 | ERC 0 violazioni, schema e BOM riproducibili |
| F1, JP1, JP2, F2, J4 | 32 stati, BR raggiungibile attraverso il ramo solo con tutti chiusi e R1 assunto integro |
| Alterazione deliberata J4.2 su copia XML | respinta sulla rete BR |
| 512 combinazioni statiche | soglia bassa 220–266 mA, alta 329–397 mA, margine minimo 0,297 V arrotondato per difetto |
| Supervisore offline | 512 combinazioni dei nove consensi, perdita, dati invalidi e riarmo verificati |

Il calcolo statico assume 3,3 V ±5%, sette resistori e shunt ±1%, guadagno ideale 50, I_RAW tra massa e alimentazione, J3 ad alta impedenza. Limite superiore adottato VCC − 2 V da [TI LM2903B-Q1 §2.9](https://www.ti.com/lit/ds/symlink/lm2903b-q1.pdf). Offset, bias, deriva, guadagno reale, guasti dei resistori, transitori e saturazione dinamica restano esclusi. Le soglie servono al modello da 0,3 A. Verificare che un fanale parzialmente guasto non resti nella finestra. Non applicare i risultati ngspice V0.2 a questa revisione.

Il supervisore è un modello Python senza GPIO. I nove consensi sono ingressi ipotetici. Un dato assente o diverso dal booleano True blocca il consenso. Il riarmo richiede una richiesta inattiva e un ciclo successivo. Il modello non rileva da solo dati obsoleti o l'arresto del processo. Servono monitoraggio hardware indipendente e prove di perdita alimentazione.

## Dati e prove mancanti

1. Identificare fanale e trattore per codice, anno e centralina. Acquisire schema dei cablaggi SX/DX, linee condivise, masse, targa, pin e connettori. Conservare separati i rami originali.
2. Su fanale smontato acquisire tensione e corrente a freddo e a regime alle tensioni ammesse dal produttore, includendo 18/24/28/32 V solo se ammesse. Registrare impulso nativo, fotometria, guasti e diagnostica OEM. Escludere profili sconosciuti, nativi o indistinguibili in guasto.
3. Definire alimentazione protetta, inversione, transitori, corto D1, SOA dei MOSFET, energia di R12, curve di F1, posizione e temperatura di apertura F2, contatto e connettori DC. La BOM è di studio. Non ordinare.
4. Verificare con modelli reali e poi in laboratorio guasti singoli e doppi, perdita sensore, comandi bloccati, contatto saldato, retroalimentazione, avvio e spegnimento. Misurare corrente residua e tempi di arresto. Ogni guasto rilevabile deve restare segnalato.
5. Solo dopo dimensionare PCB e dissipazione, uscite SX/DX, passacavi e box. Verificare DRC, temperatura, vibrazioni, tenuta, EMC e requisiti applicabili con un tecnico qualificato. Il box V0.1 e la PCB banco V0.2 non sono convalidati per questa versione.

## Registro di prova da compilare per ogni acquisizione

| ID | Fanale e lato | Trattore / ECU | V | °C | Stato / guasto | I regime | Picco e durata | Luce misurata | Diagnosi OEM | File traccia | Esito |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | |
