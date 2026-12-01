# PlayMO — Modena, kit Pisa

130 questionari integrati nel dataset canonico; 130 informative escluse. Date non comunicate. Scansioni originali fuori dal repository.

- `trascrizione_originale.csv`: trascrizione visiva originale; `999` indica una risposta vuota, `DA_VERIFICARE` conserva i dubbi iniziali.
- `correzioni_confermate.json` e `revisione.csv`: 31 risposte chiarite con l’utente.
- `questionari.json`: 130 schede definitive, tutte revisionate.
- `manifest.json`: provenienza e riconciliazione delle 260 pagine.
- `dubbi.csv`: nessun dubbio residuo.

Ricostruzione con `scripts/integra_modena.py` e integrazione tramite `scripts/integra_lucca.py`.
