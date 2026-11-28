# Verifica incrociata e dubbi residui

## 1. Cosa è stato controllato

### Controlli automatici (`build/valida.py`, ultima esecuzione: 0 errori)
- **Copertura dell'inventario.** Ogni titolo rilevato nel PDF dai livelli tipografici ha la sua scheda, con lo stesso livello, lo stesso titolo e la stessa pagina. I titoli rilevati sono: sezioni, sottosezioni, paragrafi, sottoparagrafi, box con titolo, box NOTE/WARNING e termini in corsivo degli elenchi di approfondimento.
  - Totale: **113 schede**, 56 per il cap. 1 e 57 per il cap. 10.
  - Ci sono anche **44 elenchi o tabelle**, che compaiono dentro le schede e come flashcard proprie.
- **Citazioni.** Ogni dettaglio concreto delle schede riporta una breve frase copiata dal testo. Lo script ha verificato che ogni frase compaia davvero alla pagina indicata (o a cavallo con la successiva): nessuna citazione mancante.
- **Numeri.** Ogni numero scritto nelle schede (punti, risposte, domande, elenchi, dettagli) è stato cercato solo nelle pagine della sezione (±1) e nelle pagine delle note, rispettando i confini delle cifre. Restano due segnalazioni, entrambe rimandi di pagina («p. 31», «p. 14»), non fatti.
- **Nomi propri.** Ogni nome proprio è stato cercato nel testo del capitolo. Restano 3 falsi allarmi: titoli di categoria scritti uno dopo l'altro in un elenco.
- **Termini estranei.** Ogni parola di 6 o più lettere nei campi non citati è stata confrontata, per radice, con le parole del capitolo. Le circa 180 segnalazioni le ho riviste tutte a mano: quasi tutte sono parole comuni della mia parafrasi («siccome», «rimedio», «riusare»…).
  - Ho corretto un errore: «suggerimento in grigio» (GitHub Copilot) è diventato «con un colore più chiaro», come dice il testo.
  - Ho marcato come aggiunte i termini inglesi che ho introdotto io: finetuning, streaming, template, upscale, logging.
  - Ho tolto dalle risposte modello la prima persona dell'autore (es. «alcuni team mi dicono»), che non va ripetuta come propria.
- **Completezza delle schede.** Ogni scheda ha tutti i campi, 2-3 domande di approfondimento e collegamenti verso schede esistenti.
- **Lunghezza delle risposte modello.**
  - Sezioni: 70-160 parole, cioè circa 30-60 secondi a voce.
  - Voci di elenco e box brevi: 40-130 parole.

### Controlli fatti da me
- Ho letto per intero il testo dei due capitoli, note a piè di pagina comprese, e ho scritto ogni scheda pagina per pagina accanto al testo.
- Ho guardato le immagini dove il testo da solo non bastava: Figura 1-14 (tre livelli dello stack), Figura 10-10 (architettura finale) e la pagina della Tabella 1-5.
- Dopo i controlli automatici ho riletto contro le pagine del PDF:
  - tutte le schede segnalate;
  - tutte le schede con tabelle o serie di numeri: Tabelle 1-2, 1-4, 1-5, 1-6, 10-1, dati Uber, McKinsey, investimenti (Goldman Sachs, FactSet, WallStreetZen, Scribd), Midjourney, Copilot, Chegg, IDP, LinkedIn, InstructGPT.

  Ho corretto due formulazioni troppo forti:
  - Calendly e Mailchimp: il testo dice «avrebbero potuto essere» funzioni di prodotti più grandi, non che lo erano;
  - «Anche una piccola modifica può cambiare il comportamento del modello»: la frase non è nel testo e l'ho tolta.
- Le altre parti delle risposte a voce sono parafrasi del testo. Non ho riletto parola per parola tutte le 113 risposte una seconda volta: i loro fatti (numeri, nomi, termini) sono coperti dai controlli qui sopra.

### HTML e stampa
- Ho aperto `interrogazione.html` nel browser servito da un server locale, sia a dimensione desktop sia in un'emulazione di telefono da 375 px. Non l'ho provato aprendo il file direttamente su un telefono vero.
  - Studio, Flashcard e Simulazione funzionano.
  - In Simulazione, una voce valutata «Non so» è ricomparsa dopo due domande.
  - Dopo una sequenza di 10 valutazioni, tra le «da ripassare» comparivano solo le voci valutate «Non so» o «A metà». Ho corretto un bug per cui una sezione saputa al primo colpo finiva tra le deboli: ora la prima valutazione mette «So» nella scatola 3, «A metà» nella 2 e «Non so» nella 1.
  - Dopo aver ricaricato la pagina, i progressi erano ancora salvati.
- Non ho provato a mano «Esporta» e «Importa progressi».
- Ho stampato `ripasso_cap01.html` e `ripasso_cap10.html` in PDF con Chrome: **1 pagina A4 orizzontale ciascuno**.

## 2. Spiegazioni aggiunte (non prese dal testo)
Nelle schede sono in un riquadro punteggiato con l'etichetta «Spiegazione aggiunta (non dal testo)».
- § 1.1.1.2.1, Box auto-supervisione ≠ non supervisione: l'espressione «sta a metà» è una mia sintesi.
- § 1.1.2 e § 1.4.2: il termine inglese «finetuning», che il testo italiano non usa.
- § 10.1.2.1, Guardrail sugli input: scioglimento della sigla PII (*personally identifiable information*). Nel capitolo la sigla compare senza spiegazione; a p. 29 si parla di «informazioni di identificazione personale».
- § 10.1.2.3 «streaming», § 10.1.3.2 «logging», § 10.1.6.3 e § 10.1.6.4.1 «template», § 10.2.2.2 «upscale»: termini inglesi usati da me per le espressioni italiane del testo.
- § 10.1.6.4, Rilevamento del drift: «drift» tradotto con «deriva».

Le particolarità del PDF (tabelle tagliate, refusi, contenuti letti dalle figure, ordine di stampa) sono in un riquadro grigio diverso, con l'etichetta «Nota sul testo del PDF». Sono elencate qui sotto.

## 3. Ambiguità e particolarità del testo
1. **Titolo doppio.** «Monitoraggio e osservabilità a confronto» è il titolo sia della sottosezione di p. 13 sia del box di p. 14. Ho fatto due schede:
   - § 10.1.6 «(sezione)»: obiettivo del monitoraggio e metriche MTTD, MTTR, CFR;
   - § 10.1.6.1 «(box)»: differenza tra monitoraggio e osservabilità.

   Se l'insegnante dice solo il titolo, conviene partire dal box (la differenza tra i termini) e poi aggiungere MTTD, MTTR e CFR.
2. **«Fase 1» e poi «Passo 2-5».** È la stessa sequenza di cinque passi: nel PDF il primo si chiama «Fase» e gli altri «Passo».
3. **Perfezionamento / ottimizzazione.** Nel box di p. 30 del cap. 1 il titolo dice «perfezionamento» e il testo dice «ottimizzazione» (in inglese è *finetuning*). Nella traduzione, «ottimizzazione» indica anche l'ottimizzazione dell'inferenza, che è un'altra cosa: attenzione a non confonderle.
4. **Tabella 1-5 tagliata.** Nel PDF la tabella è tagliata a destra: l'ultima colonna («Infl…», 79,6%, «A 5 e…») non si legge per intero e l'ho esclusa.
5. **Refusi del PDF.** «xact caching» (p. 9, cap. 10) invece di «exact caching». «Avverte (dall'utente)» (p. 3, cap. 1) è probabilmente una traduzione errata di «Prompt (dall'utente)». Nelle schede uso solo la forma corretta.
6. **Contenuti stampati sotto un titolo ma riferiti a una sezione più ampia.**
   - Il confronto tra feedback esplicito e implicito (p. 23) è stampato dopo «Diversità di dialogo», ma chiude tutta l'«Estrazione del feedback conversazionale».
   - La discussione sul feedback positivo (p. 27) è stampata dopo «Quando il modello ha poca fiducia», ma riguarda tutto «Quando raccogliere il feedback».

   Le ho messe nelle schede delle sezioni più ampie e l'ho segnalato.
7. **Box WARNING di p. 19 (cap. 10).** Dice soltanto che un orchestratore di pipeline IA è diverso da Airflow o Metaflow, ma non spiega in che cosa. Il consiglio sul parallelismo è nel testo subito dopo. Nella scheda non ho inventato la differenza.
8. **Pagine.** Le pagine citate sono quelle del PDF (ogni capitolo riparte da 1). Se l'insegnante usa il libro cartaceo, la numerazione sarà diversa.
9. **Figure.** Il testo dentro le figure è un'immagine. Ho letto solo la Figura 1-14 e la Figura 10-10 (i loro elenchi nelle schede sono marcati come «letti dall'immagine»). Delle altre figure uso solo la didascalia e quanto ne dice il testo.
10. **Rimandi ad altri capitoli** (2, 3, 4, 5, 6, 7, 8, 9). Sono riportati come semplici rimandi («vedi cap. X»), senza spiegarne il contenuto.

## 4. Collegamenti tra sezioni
Ogni collegamento è marcato in uno di due modi:
- **«nel testo»**: il libro lo dice o lo rimanda esplicitamente, oppure è la struttura stessa (sezione → sottosezione);
- **«proposto»**: è un mio suggerimento, per esempio tra cap. 1 e cap. 10. Sono 78. Nelle schede hanno il bordo tratteggiato, nelle pagine di ripasso un colore diverso.

## 5. Come rigenerare tutto
```
cd studio/build
python -I estrai.py --png   # testo e titoli dai PDF
python -I valida.py --report
python -I costruisci.py     # interrogazione.html, ripasso_cap01/10.html, inventario.md
```
