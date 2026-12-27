# LTS LED CONTROL 24V Multibrand — V0.1
**BOZZA DI PROGETTO — NON FABBRICARE, NON INSTALLARE SU STRADA**

## Obiettivo
Un modulo posteriore compatto per fanali LED variabili su combinazioni trattore/rimorchio 24 V, senza interfaccia CAN/EBS. Il modulo deve mantenere la diagnostica guasti del trattore e non compromettere la funzione luminosa. Nessuna compatibilità universale è dimostrata.

V0.1 comprende due progetti KiCad distinti:
- `Concept_Multicanale`: board **80 × 50 mm**, soli ingombri, fori 70 × 40 mm coerenti con il box STL V0.1. Sette aree indicano funzioni ipotizzate: freccia S/D, stop, posizione S/D, retromarcia, retronebbia. Il cablaggio reale potrebbe avere più rami; non unire linee per semplificare.
- `Prototipo_Banco`: circuito **un solo canale di misura** (60 × 40 mm), netlist e piazzamento preliminare senza routing. È separato dalla futura centralina multicanale e dal suo box; non è un dispositivo finito né una scheda da ordinare.

## Prototipo banco
Un alimentatore da laboratorio limitato in corrente (max 2 A nella prova prevista) alimenta un fanale staccato dal mezzo tramite shunt nominale 0,05 Ω. Amplificatore INA240A1-Q1, guadagno 20, teoricamente 1 V/A; alimentazione logica 3,3 V regolata esterna. A 2 A: caduta shunt 0,1 V, dissipazione 0,2 W nominale, uscita teorica 2 V. Verificare componente reale, rating, tolleranza, temperatura e layout Kelvin prima di qualsiasi realizzazione. Nessun circuito di compensazione presente. Il test di misura non prova la diagnostica dei vari marchi. Non collegare alimentazioni/sonde a un veicolo installato.

## Architettura obiettivo
- Percorso luce conservato, per ogni ramo secondo schema OEM. Studio della sicurezza in caso di circuito aperto, cortocircuito e perdita di alimentazione; un microcontrollore non deve diventare l'unico punto di guasto.
- Rilevazione della reale corrente e, se presente e verificato, del segnale di autodiagnosi fanale. Corrente normale non equivale a integrità di tutti i LED.
- Compensazione soltanto per combinazioni fanale/diagnostica OEM convalidate; predefinita OFF. In caso di guasto, profilo sconosciuto o surriscaldamento, non deve mascherare gli avvisi del veicolo.
- Qualunque carico aggiuntivo richiede verifica potenza, duty cycle, limiti delle uscite OEM, interazione con impulsi freddi/caldi, rilevamento guasto, dispersione termica e componenti automotive. Resistenze continue in un piccolo box sigillato non sono l'obiettivo.
- Esempio esclusivamente termico: se una funzione tradizionale consuma 21 W e il fanale LED ne consuma 3 W, il divario è 18 W alla stessa tensione nominale; su più canali diventerebbe incompatibile con un piccolo involucro senza progettazione termica. Non si presume che la diagnostica necessiti di quella potenza né che tolleri un carico artificiale.
- Alimentazione protetta da inversione, transitori automobilistici, sovracorrente e temperatura, con verifica EMC e compatibilità elettrica/meccanica; non chiamare il prototipo "IP67" o "omologato".
- ISO 13207-1 si riferisce ai LED per indicatori di direzione, prevalentemente 24 V; non è una garanzia per stop, posizioni, tutta la combinazione o qualunque fanale.
- Box: prototipo meccanico separato. Per uso definitivo in ambiente automotive, progettare dissipazione in alluminio, connettori specifici, guarnizioni e prove.

## Stato 27/12/2026
- KiCad 10 ha aperto lo schema, esportato la netlist e generato il PDF.
- ERC schematico 0 errori / 0 warning; netlist 5 reti verificata.
- DRC di piazzamento 0 violazioni geometriche, **16 connessioni mancanti volute poiché non instradate**. Non confondere con PCB approvata. Nessun Gerber, assieme, simulazione EMC o collaudo fisico.

## Fonti tecniche primarie
- ISO 13207-1: https://www.iso.org/standard/53505.html
- HELLA, LED lamp control units: https://www.hella.com/soe/en/Products/Product-detail-4957/?pid=2740
- TI INA240-Q1: https://www.ti.com/product/INA240-Q1
- TI, protezione alimentazioni veicoli 12/24 V: https://www.ti.com/tool/TIDA-01167
- Regolamento UNECE R48 (rilevamento guasto frecce rimorchio, riferimento storico da verificare per revisione applicabile): https://unece.org/fileadmin/DAM/trans/main/wp29/wp29regs/r048r5e.pdf

## Prossimo gate
Raccogliere su banco autorizzato un campione di fanali LED e dati diagnostici delle centraline dei trattori, definire il connettore/cablaggio richiesto, il comportamento effettivo in presenza di guasti e il limite termico; solo dopo progettare, simulare e validare la sezione compensativa. Per impiego su strada è necessaria verifica da tecnico/organismo competente delle regole effettivamente applicabili.
