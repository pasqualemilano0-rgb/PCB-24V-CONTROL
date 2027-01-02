# V0.12 · Modello offline del primo avvio

Eseguire `cd V0.12 && python3 -m unittest -v test_avvio`. Richiede V0.7/termica.py. Nessun comando fisico. Lo schema, il firmware e la persistenza SQLite della V0.7 rimangono invariati. Non usare il modello per abilitare la potenza.

Si ipotizzano campioni distanti al massimo 5 ms, per almeno 15 ms dopo il reset, con entrambe le temperature inferiori a 50 °C e tutti i consensi di base già positivi. Questi tempi sono obiettivi da misurare. I consensi rappresentano esiti esterni e non dimostrano che l'autotest dei MOSFET o del fanale sia eseguibile in tale finestra. PRONTO indica solo idoneità teorica. Profilo sconosciuto o memoria assente bloccano il modello.

Dopo uno sgancio servono autorizzazione al recupero e 30 s consecutivi sotto 50 °C. Un arresto durante il recupero azzera il tempo accumulato, non l'evento. Al secondo sgancio il blocco resta. Un'interruzione improvvisa deve risultare come sessione sporca alla ripartenza. Memoria è una fotografia logica fornita dal banco. Il chiamante dovrà registrare la sessione prima dell'avvio e confermare spegnimento e salvataggio prima di dichiarare una pausa ordinata. Non assumere memoria pulita solo perché manca alimentazione. Un watchdog fisico deve agire anche se i campioni cessano del tutto.
