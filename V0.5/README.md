# Interblocco termico automatico per J4 · V0.5

Studio da banco per la V0.4 a un canale. Lasciare JP1 e JP2 assenti. Nessuna prova fisica. Il rilevamento è indipendente dal software. La V0.4 mantiene F2 termico monouso come protezione separata da dimensionare.

## Funzione

K51 è un relè monostabile DPDT. La bobina richiede alimentazione ausiliaria isolata, F51 integro, entrambi i termostati chiusi e il consenso esterno. SW51 eccita il relè, 11–14 mantiene la bobina e 21–24 chiude il contatto verso J4. La perdita di uno dei consensi interrompe l'alimentazione della bobina. A rilascio avvenuto, con SW51 libero, il ripristino delle condizioni non riattiva il ramo. Il percorso del fanale resta separato.

## Interfacce e materiali esterni alla BOM KiCad

| Porta | Elemento richiesto |
|---|---|
| J51 | Alimentazione ausiliaria da banco 12 V DC isolata e limitata, pin 1 positivo, 2 ritorno. Non dalla linea lampeggiante |
| J52 | TS1 termostato NC ad apertura in salita, accoppiato termicamente e isolato elettricamente da Q1 |
| J53 | TS2 termostato NC ad apertura in salita, accoppiato a R12 con fissaggio verificato |
| J54 | Contatto pulito NO di consenso continuo del supervisore esterno, aperto a riposo e in guasto. Non usare il comando impulsivo |
| J55 | Contatto pulito di potenza, 1 verso J4.1 e 2 verso J4.2 della V0.4. Nessuna alimentazione ausiliaria su J4 |

La BOM elenca i componenti nello schema, compresi i connettori. Aggiungere i due termostati, il consenso esterno e il cablaggio separatamente. La numerazione di K51 è funzionale. Verificare la corrispondenza con i terminali del componente scelto.

## Dimensionamento ancora aperto

- K51 deve poter interrompere il carico DC effettivo alla massima tensione, inclusi i guasti previsti. Verificare separatamente il minimo carico affidabile del contatto di autoritenuta, la corrente di bobina, F51 e D51. Il diodo di ricircolo ritarda il rilascio. Misurare il tempo totale fino a corrente di ramo nulla entro la risoluzione strumentale.
- Definire TS1 e TS2 separatamente. Per ogni punto, richiedere che soglia nominale più tolleranza positiva, differenza tra punto caldo e sensore, sovraelongazione dopo lo sgancio e margine restino sotto il limite ammesso del componente più vulnerabile. Misurare nel contenitore definitivo nelle peggiori condizioni previste. Verificare isteresi, corrente minima, interruzione DC e durata dei contatti. Una soglia fissa comune non è convalidata.
- La protezione termica lenta non copre il singolo impulso fuori SOA. Servono limitazione elettrica e coordinamento con F1/F2. Non usare come unico dispositivo di protezione.

## Verifiche e limiti

Eseguire `bash V0.5/check.sh` dalla radice con KiCad 10.0.8, librerie standard e Python 3. Il test usa la netlist della V0.4 per verificare J4 e quella della V0.5 per ricostruire il circuito di bobina. I contatti e il rilascio sono ideali. Nessuna simulazione termica o misura di corrente.

| Caso | Esito previsto o rischio |
|---|---|
| TS1 o TS2 aperto, cavo interrotto, consenso assente, perdita prolungata di 12 V | Bobina disalimentata |
| Ripristino dopo rilascio completo, SW51 libero | Resta spento |
| SW51 mantenuto o contatto 11–14 saldato | Possibile ripartenza. Prevedere riarmo sorvegliato prima dell'uso |
| 21–24 saldato | Possibile mancata apertura. Verificare feedback e protezione indipendente |
| Sensore in corto o fisicamente staccato ma collegato | Guasto non rilevato dalla catena NC |
| Interruzione più breve del rilascio | Sgancio non garantito |

Prima della selezione definitiva verificare la catena isolata con carico fittizio, simulando separatamente i due contatti aperti, la perdita dei consensi e il riarmo mantenuto. Registrare temperature, ritardi e corrente residua. Non collegare al veicolo.
