# HEPscape! - Analisi dei questionari

## Workbook principale unico

Tutti i dati sono in **[data/questionari.xlsx](data/questionari.xlsx)**: **1124 questionari**, di cui **479 a Lucca con il kit Pisa** e **77 a Napoli con il kit Napoli, evento Futuro Remoto**, e **130 a Modena con il kit Pisa, evento PlayMO**. È l'unico workbook Excel mantenuto nel repository. I vecchi Excel separati per lotto sono stati rimossi per evitare versioni divergenti; le fonti storiche restano nei JSON.

Il workbook contiene:

- **Dati codificati**: Q1-Q11, città, origine del kit ed evento, con filtri e legenda.
- **Risposte originali**: trascrizioni originali, riferimenti a foto/PDF e note sulle correzioni.
- **Revisioni Lucca**: 29 risposte confermate dall'utente e tre esclusioni integrali.
- **Revisioni Napoli**: 12 risposte dubbie confermate dall’utente; nessuna esclusione integrale.
- **Revisioni Modena**: 31 risposte dubbie confermate dall’utente; nessun dubbio residuo.

Le pagine 117 di `doc02561220261103172141.pdf`, 175 di `doc02560220261103162738.pdf` e 13 di `doc02560920261103170155.pdf` sono escluse da dati e analisi. Nel registro restano soltanto identificativo e motivo dell'esclusione. Nessuna risposta ambigua è stata risolta arbitrariamente. La trascrizione iniziale resta conservata come fonte, non come schede incluse.

| Kit | Città ed eventi | Schede |
| --- | --- | ---: |
| Roma | Avezzano ERN2026 (158), Potenza Lucania is comics (113) | 271 |
| Perugia | Terni ERN2026 | 46 |
| Bari | Bari ERN2026 | 98 |
| Pisa | Pisa ERN2026 (23), Lucca Comics & Games 2026 (479), Modena PlayMO (130) | 632 |
| Napoli | Napoli, Futuro Remoto | 77 |
| Totale | Tutti gli eventi | 1124 |

## Report aggiornati

- [Tutti i dati](reports/complessivo/HEPscape_raccolta_grafici.pdf): 1124 schede, tutte le domande, approfondimenti e word wall.
- [Solo Napoli, kit Napoli](kits/napoli/napoli/FR2026/HEPscape_raccolta_grafici.pdf): 77 schede, evento Futuro Remoto.
- [Solo Lucca, kit Pisa](kits/pisa/lucca/LCG2026/HEPscape_raccolta_grafici.pdf): 479 schede, gli stessi grafici.
- [Confronto fra kit, tutti gli eventi](reports/confronto-kit/tutti-gli-eventi/HEPscape_confronto_kit.pdf): aggregazione degli eventi di ogni kit, tabella iniziale di numerosità e word wall a cinque colori.

PNG, SVG, tabelle CSV e manifest sono nelle rispettive cartelle. I report storici di altri eventi restano disponibili, ma non rappresentano il campione integrato corrente.

Ogni scheda pesa allo stesso modo: non si assegna lo stesso peso agli eventi. Le percentuali sono calcolate sui validi della domanda e del kit; 999 indica soltanto una risposta vuota. Nei confronti a due variabili servono entrambe le risposte. “Preferisco non rispondere” resta una categoria esplicita dove prevista. Nessun dubbio residuo di Lucca, Napoli o Modena.

Il confronto fra kit è descrittivo: eventi, età e pubblici differiscono. Non misura un effetto causale del kit. I gruppi con meno di 10 risposte sono segnalati con un asterisco. Q4 e Q5 misurano cambiamenti dichiarati, non differenze rispetto a una misura pre-attività.

## Installazione e analisi

Richiede Python 3.10 o successivo:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
```

Su Windows l'attivazione è `.venv\Scripts\Activate.ps1`.

Tutte le analisi correnti leggono lo stesso workbook:

```sh
hepscape plots data/questionari.xlsx --kit tutti --all-locations --out work/tutti
hepscape plots data/questionari.xlsx --kit Pisa --city Lucca --event 'Lucca Comics & Games 2026' --out work/lucca
hepscape plots data/questionari.xlsx --kit Pisa --all-locations --out work/pisa-tutti-eventi
python scripts/report_complessivo.py
PYTHONPATH=. python scripts/confronta_kit.py data/questionari.xlsx --kits Roma Perugia Bari Pisa Napoli --event 'Tutti gli eventi' --out reports/confronto-kit/tutti-gli-eventi
```

`--event` imposta il titolo del report, non filtra le righe. I filtri di analisi sono kit e città. Il confronto aggregato usa la colonna `evento` per documentare le raccolte nella tabella iniziale.

## Fonti, correzioni e rigenerazione

Le fonti riutilizzabili sono:

- `data/ern2026/questionari_verificati.json`: 325 schede storiche.
- `data/LIC2026/questionari.json`: 113 schede Potenza.
- `data/LCG2026/trascrizione_originale.tsv`: fonte Lucca, 482 righe originali.
- `data/LCG2026/correzioni_confermate.json`: 29 correzioni e tre esclusioni richieste dall'utente.
- `data/LCG2026/questionari.json`: 479 schede Lucca incluse, con originali e note.
- `data/FR2026/trascrizione_originale.csv`: 77 questionari di Napoli, evento Futuro Remoto; 68 pagine informative escluse dal conteggio.
- `data/FR2026/correzioni_confermate.json`: 12 risposte chiarite con l’utente.
- `data/FR2026/questionari.json`: 77 schede Napoli incluse, con originali e note.
- `data/questionari.json`: dataset integrato canonico, 1124 schede con evento per record.

Non modificare manualmente contemporaneamente fonti ed Excel: le correzioni vanno registrate nelle fonti e il workbook va rigenerato. Non dedurre date degli eventi dai timestamp dei PDF.

```sh
python scripts/integra_lucca.py
node scripts/build_questionari_integrati.mjs
python scripts/integra_lucca.py --reports
PYTHONPATH=. python scripts/confronta_kit.py data/questionari.xlsx --kits Roma Perugia Bari Pisa Napoli --event 'Tutti gli eventi' --out reports/confronto-kit/tutti-gli-eventi
```

Il builder Excel richiede Node e `@oai/artifact-tool` disponibile nel suo percorso di risoluzione. Il comando si esegue dalla radice del repository. Il payload temporaneo in `work/` si rigenera dalle fonti versionate; i report leggono l'Excel canonico, senza bypassare il workbook con un array alternativo.

## Nuovi lotti e codifica

Il programma lavora localmente: non chiama OpenAI e non legge autonomamente fotografie. Per trascrivere nuove schede usare [le istruzioni](docs/PROMPT_CHAT.md) e il [modello CSV](examples/trascrizione_modello.csv). I comandi `hepscape import-chat`, `hepscape review`, `hepscape merge` e `hepscape workbook` restano disponibili per preparare e verificare lotti, anche di un singolo evento. Le bozze vanno in `work/`, non diventano workbook principali separati.

Le codifiche ufficiali sono in `hepscape/schema.py` e nelle legende dell'Excel. Q2 conserva il testo originale; nel foglio codificato è in maiuscolo. Si conta la presenza per scheda di ogni parola, accorpando soltanto le varianti esplicite in `hepscape/words.py` ed escludendo annotazioni editoriali. Il word wall usa conteggi grezzi, mentre il confronto delle parole usa percentuali sulle Q2 valide del kit.

## Verifiche e pubblicazione

```sh
python -m pytest -q
```

I test verificano codifica, revisione, duplicati, conservazione delle schede storiche, correzioni Lucca, Napoli e Modena, esclusioni integrali e corrispondenza tra dataset e workbook principale. Le scansioni originali non sono pubblicate. Prima di nuovi push verificare eventuali dati personali nei testi liberi. I nuovi dati non vengono caricati automaticamente su GitHub.

La [provenienza](docs/PROVENIENZA.md) documenta il lotto iniziale. Il codice è distribuito con [licenza MIT](LICENSE); questa non concede diritti aggiuntivi sui dati, sulle fotografie o sul marchio HEPscape!.

### Modena — PlayMO

130 questionari, città Modena, kit Pisa. Le 130 informative sono escluse dal conteggio. Trascrizione e 31 risposte confermate in `data/PLAYMO2026/`. Date non comunicate. Report: [Modena](kits/pisa/modena/PLAYMO2026/HEPscape_raccolta_grafici.pdf). Il workbook comprende il foglio **Revisioni Modena**.
