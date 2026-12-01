# Napoli - Futuro Remoto

Città e kit: **Napoli**. Evento confermato dall’utente: **Futuro Remoto**. Date non comunicate.

- 2 PDF, 145 pagine: 77 questionari (34 + 43), 68 pagine informative non conteggiate come partecipanti.
- `trascrizione_originale.csv`: trascrizione iniziale con riferimenti ai PDF e alle pagine. I segnaposto `DA_VERIFICARE` sono conservati soltanto come traccia iniziale.
- `correzioni_confermate.json`: tutte le 12 risposte dubbie chiarite con l’utente.
- `questionari.json`: 77 schede incluse nel dataset canonico, nessun dubbio residuo. Le altre risposte sono state controllate visivamente; la conferma dell’utente riguarda le 12 correzioni.
- `revisione.csv` e `dubbi.csv`: registro delle risposte confermate.
- `manifest.json`: hash dei PDF, classificazione di ogni pagina, stato dell’integrazione.

`999` indica soltanto una risposta vuota. Le scansioni e i ritagli restano locali; annotazioni marginali estranee alle domande non sono trascritte. Per Q2 della pagina 53 del primo PDF, l’utente ha indicato come vuota la seconda parola: rimane la parola leggibile «divertente».

Le 77 schede sono incluse in `data/questionari.json` e nel workbook unico `data/questionari.xlsx`. Il corpus storico di 917 schede è conservato invariato; il totale è 994.
