"""Regression checks for confirmed Lucca corrections and the canonical workbook."""
import json
from collections import Counter
from pathlib import Path
from hepscape.schema import QUESTIONS, coded, load
from hepscape.workbook import read_workbook

ROOT = Path(__file__).resolve().parents[1]


def test_canonical_workbook_matches_all_reviewed_records():
    data = load(ROOT/'data/questionari.json', require_review=True)
    rows = read_workbook(ROOT/'data/questionari.xlsx', include_event=True)
    assert len(rows) == len(data['records']) == 1124
    from openpyxl import load_workbook
    workbook = load_workbook(ROOT/'data/questionari.xlsx')
    assert workbook['Dati codificati'].freeze_panes == 'B7'
    assert len(workbook['Dati codificati'].data_validations.dataValidation) == 10
    assert len({r[0] for r in rows}) == 1124
    assert Counter(r[13] for r in rows) == {'Roma': 271, 'Perugia': 46, 'Bari': 98, 'Pisa': 632, 'Napoli': 77}
    for record, row in zip(data['records'], rows):
        assert row == (record['id'], *[coded(q, record['answers'][q]) for q in QUESTIONS], record['city'], record['kit'], record['event'])


def test_lucca_confirmed_corrections_and_whole_sheet_exclusions():
    review = json.loads((ROOT/'data/LCG2026/correzioni_confermate.json').read_text())
    lucca = load(ROOT/'data/LCG2026/questionari.json', require_review=True)['records']
    by_source = {r['source']: r for r in lucca}
    assert len(lucca) == 479 and len(review['corrections']) == 29
    for change in review['corrections']:
        record = by_source[f"{change['pdf']}#page={change['page']}"]
        assert record['answers'][change['question']] == change['value']
        assert change['question'] in record['notes']
    for excluded in review['exclusions']:
        assert f"{excluded['pdf']}#page={excluded['page']}" not in by_source
    assert all(not r['issues'] for r in lucca)


def test_historical_records_unchanged_in_canonical_dataset():
    canonical = load(ROOT/'data/questionari.json', require_review=True)['records']
    expected = []
    for path in ['data/ern2026/questionari_verificati.json', 'data/LIC2026/questionari.json']:
        data = load(ROOT/path, require_review=True)
        expected.extend([{**r, 'event': data['event']} for r in data['records']])
    assert canonical[:438] == expected


def test_napoli_confirmed_answers_and_source_reconciliation():
    folder = ROOT/'data/FR2026'
    data = load(folder/'questionari.json', require_review=True)
    review = json.loads((folder/'correzioni_confermate.json').read_text())
    manifest = json.loads((folder/'manifest.json').read_text())
    assert len(data['records']) == 77
    assert manifest['pending_answers'] == 0
    assert sum(len(s['questionnaire_pages']) for s in manifest['sources']) == 77
    assert sum(len(s['information_pages']) for s in manifest['sources']) == 68
    by_source = {r['source']: r for r in data['records']}
    assert len(review['corrections']) == 12
    for change in review['corrections']:
        record = by_source[f"{change['pdf']}#page={change['page']}"]
        assert record['answers'][change['question']] == change['value']
    assert all(r['city'] == r['kit'] == 'Napoli' and not r['issues'] for r in data['records'])
    # Original ambiguities remain in the audit, not among analyzed words.
    assert all(r['answers']['Q2'] != 'DA_VERIFICARE' for r in data['records'])
    assert load(ROOT/'data/questionari.json')['records'][917:994] == data['records']


def test_modena_confirmed_answers_and_source_reconciliation():
    folder = ROOT/'data/PLAYMO2026'
    data = load(folder/'questionari.json', require_review=True)
    changes = json.loads((folder/'correzioni_confermate.json').read_text())['corrections']
    manifest = json.loads((folder/'manifest.json').read_text())
    assert len(data['records']) == 130
    assert len(changes) == 31 and manifest['pending_answers'] == 0
    source = manifest['sources'][0]
    assert len(source['questionnaire_pages']) == len(source['information_pages']) == 130
    assert set(source['questionnaire_pages']).isdisjoint(source['information_pages'])
    assert set(source['questionnaire_pages'] + source['information_pages']) == set(range(1,261))
    by_source = {r['source']: r for r in data['records']}
    for c in changes:
        assert by_source[f"{c['pdf']}#page={c['page']}"]['answers'][c['question']] == c['value']
    assert all(r['city']=='Modena' and r['kit']=='Pisa' and r['event']=='PlayMO' and not r['issues'] for r in data['records'])
    assert load(ROOT/'data/questionari.json')['records'][994:] == data['records']
