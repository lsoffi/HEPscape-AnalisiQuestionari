"""Resolve the Modena transcription using the user user-confirmed corrections."""
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hepscape.schema import QUESTIONS, OPTIONS, validate


def prepare():
    folder = ROOT / 'data/PLAYMO2026'
    source = folder / 'trascrizione_originale.csv'
    changes = json.loads((folder / 'correzioni_confermate.json').read_text())['corrections']
    corrections = {(c['pdf'], c['page'], c['question']): c for c in changes}
    if len(corrections) != 31:
        raise ValueError('Occorrono le 31 correzioni confermate, senza duplicati.')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    records, applied, audit = [], set(), []
    for row in csv.DictReader(source.open(encoding='utf-8')):
        pdf, page = row['Foto'].split('#page=')
        record = dict(id=row['ID'], city='Modena', kit='Pisa', event='PlayMO',
                      source=row['Foto'], source_sha256=digest, answers={}, originals={},
                      reviewed={}, issues={}, notes={},
                      provenance={'method': 'Trascrizione visiva; dubbi chiariti con l’utente',
                                  'review': 'data/PLAYMO2026/correzioni_confermate.json'})
        for q in QUESTIONS:
            raw = row[q]
            key = (pdf, int(page), q)
            record['originals'][q] = raw
            if key in corrections:
                change = corrections[key]
                value = change['value']
                applied.add(key)
                label = value if q == 'Q2' else ('risposta vuota' if value is None else OPTIONS[q][value])
                record['notes'][q] = f'Risposta confermata dall’utente: {label}'
                if change.get('note'):
                    record['notes'][q] += '. ' + change['note']
                audit.append([row['ID'], pdf, int(page), q, raw, label, 'SI'])
            elif raw == 'DA_VERIFICARE':
                raise ValueError(f'Dubbio non risolto: {row["ID"]} {q}')
            else:
                value = None if raw == '999' else raw if q == 'Q2' else int(raw)
            record['answers'][q] = value
            record['reviewed'][q] = True
        records.append(record)
    assert applied == set(corrections) and len(records) == 130
    data = dict(version=1, event='PlayMO', records=records,
                status='Trascrizione controllata visivamente; 31 dubbi confermati dall’utente')
    validate(data, require_review=True)
    (folder / 'questionari.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    with (folder / 'revisione.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ID', 'nome_pdf', 'pagina_risposte', 'domanda', 'originale', 'correzione', 'confermato'])
        w.writerows(audit)
    manifest = json.loads((folder / 'manifest.json').read_text())
    manifest.update(pending_answers=0, confirmed_corrections=31,
                    status='Integrato; 31 dubbi risolti con l’utente', included_in_canonical_dataset=True)
    (folder / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    return audit


if __name__ == '__main__':
    prepare()
