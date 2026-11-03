# Confronto tra kit, aggregato sugli eventi

920 questionari. Ogni scheda ha lo stesso peso: non si attribuisce lo stesso peso a ciascun evento. Le percentuali usano i validi del rispettivo kit e della domanda.

| Kit | Eventi e città inclusi | Schede |
| --- | --- | ---: |
| Roma | ERN2026 Avezzano 158 + Lucania is comics Potenza 113 | 271 |
| Perugia | ERN2026 Terni | 46 |
| Bari | ERN2026 Bari | 98 |
| Pisa | ERN2026 Pisa 23 + Lucca Comics & Games 2026 Lucca 482 | 505 |

Colori coerenti con i report precedenti. Include domande chiuse, mancanti, approfondimenti per età, familiarità e occasioni, combinazioni di risposte, parole Q2 e word wall a quattro colori. La tabella di pagina 2 distingue città ed evento.

Report provvisorio: le 40 risposte dubbie di Lucca sono escluse soltanto dalla domanda interessata. Nel workbook originale sono distinte dalle risposte vuote. Nei grafici dei mancanti e nella colonna `vuote` del CSV sono conteggiate insieme ai vuoti; dettaglio separato nel manifest della raccolta Lucca e nel foglio Da verificare del workbook.

I pubblici e gli eventi differiscono: il confronto è descrittivo e non misura un effetto causale del kit. Per Pisa, Lucca costituisce 482 delle 505 schede. Il word wall usa conteggi grezzi per kit; le tavole delle parole mostrano invece percentuali normalizzate per risposte Q2 valide.

Rigenerazione dalla radice:

```sh
python scripts/integra_lucca.py
PYTHONPATH=. python scripts/confronta_kit.py outputs/lucca-20261103/questionari_completi.xlsx --analysis-json work/lucca-20261103/payload.json --kits Roma Perugia Bari Pisa --event 'Tutti gli eventi - provvisorio (vuoti e dubbi esclusi)' --out reports/confronto-kit/tutti-gli-eventi
```

Dati e report pubblicati su GitHub su richiesta dell’utente.
