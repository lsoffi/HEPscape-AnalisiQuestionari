# Lucca Comics & Games 2026 - kit Pisa

482 questionari dalla tabella TSV fornita il 3 novembre 2026. Città Lucca, origine del kit Pisa, evento Lucca Comics & Games 2026. Nessuna data giornaliera è stata dedotta dai timestamp di scansione.

La fonte originale è `trascrizione_originale.tsv`, conservata integralmente. Ogni scheda ha un ID stabile composto da kit, evento, PDF e pagina. Nessun duplicato PDF/pagina nelle 482 righe. Il JSON conserva risposte e originali, con issues/reviewed per le ambiguità.

40 celle in 31 schede non sono interpretabili come risposta singola. Sono elencate in `revisione.csv` e nel foglio Da verificare del workbook integrato. NON_RISPOSTO diventa null nel JSON e 999 nell'Excel. Le risposte multiple, AMBIGUA e ALTRO non previsto diventano DA VERIFICARE nell'Excel, con originale conservato. Non sono state risolte automaticamente, inclusa la risposta sulla residenza a Marlia. Nel JSON una risposta dubbia ha answers=null ma issues presente e reviewed=false, mentre una risposta vuota ha issues assente.

Le risposte testuali Q2 restano originali nel foglio originale; nell'Excel codificato sono in maiuscolo. Le annotazioni tra parentesi quadre sono escluse dalla conta delle parole dal motore esistente. Q2 interamente illeggibile resta da verificare; Q2 parzialmente leggibile contribuisce con la parte leggibile.

I report sono provvisori: l'array numerico usato dalle figure esclude sia vuoti sia risposte non interpretabili per singola domanda. La tavola dei mancanti somma queste due cause; i conteggi distinti sono nel manifest e nel payload di rigenerazione. Le altre risposte della scheda restano utilizzabili. Le incertezze di trascrizione non sono errori statistici stimati.

Le 438 schede ERN2026 e LIC2026 sono conservate una sola volta nel workbook integrato da 920 schede. Le fonti storiche non sono sovrascritte. La cartella outputs contiene il workbook integrato; report complessivo in reports/complessivo e report Lucca in kits/pisa/lucca/LCG2026.

La trascrizione non è stata confrontata con i PDF originali. Dati e report pubblicati su GitHub su richiesta dell’utente.
