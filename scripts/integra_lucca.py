"""Build the single canonical dataset, applying confirmed Lucca corrections."""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hepscape.schema import QUESTIONS, OPTIONS, validate
from hepscape.workbook import read_workbook

EVENT = 'Lucca Comics & Games 2026'
SOURCE = ROOT / 'data/LCG2026/trascrizione_originale.tsv'
OUT = ROOT / 'work/lucca-20261103'
WORKBOOK = ROOT / 'data/questionari.xlsx'


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    review = json.loads((SOURCE.parent / 'correzioni_confermate.json').read_text())
    corrections = {(r['pdf'], r['page'], r['question']): r for r in review['corrections']}
    exclusions = {(r['pdf'], r['page']): r for r in review['exclusions']}
    source_rows = list(csv.DictReader(SOURCE.open(encoding='utf-8'), delimiter='\t'))
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    records, audit, seen, applied, excluded = [], [], set(), set(), set()
    normalize = lambda text: text.strip().replace('–', '-').replace('’', "'")
    for row in source_rows:
        key = (row['nome_pdf'], int(row['pagina_risposte']))
        if key in seen:
            raise ValueError(f'Duplicate PDF/page: {key}')
        seen.add(key)
        identity = f"PISA-LUCCA-2026-{Path(key[0]).stem}-P{key[1]:03d}"
        if key in exclusions:
            excluded.add(key)
            audit.append([identity, *key, 'INTERA SCHEDA', '', 'Esclusa', 'SI'])
            continue
        record = dict(id=identity, city='Lucca', kit='Pisa', event=EVENT,
                      source=f'{key[0]}#page={key[1]}', source_sha256=digest,
                      answers={}, originals={}, reviewed={}, issues={}, notes={})
        for question in QUESTIONS:
            original = row[question.lower()].strip()
            record['originals'][question] = original
            correction_key = (*key, question)
            if correction_key in corrections:
                value = corrections[correction_key]['value']
                applied.add(correction_key)
                label = OPTIONS[question][value]
                record['notes'][question] = f'Correzione confermata dall’utente: {original} -> {label}'
                audit.append([identity, *key, question, original, label, 'SI'])
            elif original == 'NON_RISPOSTO':
                value = None
            elif question == 'Q2':
                if not re.sub(r'\[[^\]]*\]', '', original).strip():
                    raise ValueError(f'Testo non risolto: {identity} {question}')
                value = original
                if '[' in original:
                    record['notes'][question] = 'Parte leggibile conservata; annotazioni editoriali escluse dalle parole.'
            else:
                choices = {normalize(label): i for i, label in enumerate(OPTIONS[question])}
                if normalize(original) not in choices:
                    raise ValueError(f'Risposta non risolta: {identity} {question}: {original}')
                value = choices[normalize(original)]
            record['answers'][question] = value
            record['reviewed'][question] = True
        records.append(record)
    assert applied == set(corrections) and excluded == set(exclusions)
    assert len(source_rows) == 482 and len(records) == 479
    dataset = dict(version=1, event=EVENT, records=records, source_sha256=digest,
                   status='Correzioni confermate; tre schede escluse integralmente')
    validate(dataset, require_review=True)
    (SOURCE.parent / 'questionari.json').write_text(json.dumps(dataset, ensure_ascii=False, indent=2)+'\n')
    with (SOURCE.parent / 'revisione.csv').open('w') as stream:
        writer = csv.writer(stream)
        writer.writerow(['ID', 'nome_pdf', 'pagina_risposte', 'domanda', 'originale', 'correzione', 'confermato'])
        writer.writerows(audit)
    from integra_napoli import prepare as prepare_napoli
    napoli_audit = prepare_napoli()
    from integra_modena import prepare as prepare_modena
    modena_audit = prepare_modena()
    combined, provenance = [], []
    for source in [ROOT/'data/ern2026/questionari_verificati.json', ROOT/'data/LIC2026/questionari.json', SOURCE.parent/'questionari.json', ROOT/'data/FR2026/questionari.json', ROOT/'data/PLAYMO2026/questionari.json']:
        data = json.loads(source.read_text())
        validate(data, require_review=True)
        combined.extend([{**r, 'event': data['event']} for r in data['records']])
        provenance.append(dict(path=str(source.relative_to(ROOT)), questionnaires=len(data['records']),
                               sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    assert len(combined) == 1124 and len({r['id'] for r in combined}) == 1124
    canonical = dict(version=1, event='Tutti gli eventi', records=combined, sources=provenance)
    validate(canonical, require_review=True)
    (ROOT/'data/questionari.json').write_text(json.dumps(canonical, ensure_ascii=False, indent=2)+'\n')
    headers = ['ID', *QUESTIONS, 'Città', 'Origine del kit', 'evento']
    rawheaders = ['ID', *QUESTIONS, 'Note della scheda', 'Foto originale', 'Città', 'Origine del kit', 'Revisione', 'SHA256 foto', 'evento']
    metadata = [[QUESTIONS.get(h, h) for h in headers], []]
    for h in headers:
        legend = '\n'.join(f'{i} = {v}' for i, v in enumerate(OPTIONS[h]))+'\n999 = risposta vuota' if h in OPTIONS else 'Testo in MAIUSCOLO\n999 = risposta vuota' if h=='Q2' else 'Metadato della scheda'
        metadata[1].append(legend)
    coded, raw = [], []
    for r in combined:
        values = [999 if v is None else v.upper() if q=='Q2' else v for q, v in r['answers'].items()]
        coded.append([r['id'], *values, r['city'], r['kit'], r['event']])
        raw.append([r['id'], *[r.get('originals', {}).get(q, '') for q in QUESTIONS],
                    '\n'.join(f'{q}: {v}' for q, v in r.get('notes', {}).items()), r.get('source', ''),
                    r['city'], r['kit'], 'Confermata', r.get('source_sha256', ''), r['event']])
    analysis = [r[:14] for r in coded]
    lucca = [r for r in analysis if r[12]=='Lucca']
    stats = dict(total=len(combined), lucca=479, napoli=77, modena=130, napoli_corrections=len(napoli_audit), corrections=len(applied), excluded_sheets=len(excluded), pending_cells=0,
                 kits=dict(Counter(r[13] for r in analysis)),
                 blank_by_question={q: sum(r['answers'][q] is None for r in records) for q in QUESTIONS})
    payload = dict(options=OPTIONS, headers=headers, rawheaders=rawheaders, metadata=metadata, coded=coded, raw=raw,
                   audit=audit, napoli_audit=napoli_audit, modena_audit=modena_audit, analysis=analysis, lucca_analysis=lucca, provenance=provenance, stats=stats)
    (OUT/'payload.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(stats, ensure_ascii=False))
    return payload


def reports(payload=None, *, overall_only=False):
    from hepscape.plots import generate
    rows = read_workbook(WORKBOOK)
    assert len(rows) == len(json.loads((ROOT/'data/questionari.json').read_text())['records'])
    selections = [(ROOT/'reports/complessivo', 'Tutti gli eventi', None, None),
                  (ROOT/'kits/pisa/lucca/LCG2026', EVENT, 'Pisa', 'Lucca'),
                  (ROOT/'kits/napoli/napoli/FR2026', 'Futuro Remoto', 'Napoli', 'Napoli'),
                  (ROOT/'kits/pisa/modena/PLAYMO2026', 'PlayMO', 'Pisa', 'Modena')]
    if overall_only:
        selections = selections[:1]
    for output, event, kit, city in selections:
        generate(WORKBOOK, output, event, kit=kit, city=city, compare_kits=False, compare_cities=False,
                 source_description='data/questionari.xlsx - workbook principale unico')
        path = output/'manifest.json'
        manifest = json.loads(path.read_text())
        manifest.update(workbook='data/questionari.xlsx', provisional=False,
                        review=['data/PLAYMO2026/correzioni_confermate.json'] if city == 'Modena' else
                               ['data/FR2026/correzioni_confermate.json'] if kit == 'Napoli' else
                               ['data/LCG2026/correzioni_confermate.json'] if kit == 'Pisa' else
                               ['data/LCG2026/correzioni_confermate.json', 'data/FR2026/correzioni_confermate.json', 'data/PLAYMO2026/correzioni_confermate.json'],
                        excluded_lucca_pages=[] if city in ('Napoli', 'Modena') else [117, 175, 13])
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    if '--reports' in sys.argv:
        reports()
    else:
        prepare()
