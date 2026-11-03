"""Normalize the supplied Lucca TSV, preserving unresolved marks and provenance."""
import csv, hashlib, json, re, sys
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from hepscape.schema import QUESTIONS, OPTIONS
from hepscape.workbook import read_workbook

EVENT='Lucca Comics & Games 2026'
SOURCE=ROOT/'data/LCG2026/trascrizione_originale.tsv'
OUT=ROOT/'work/lucca-20261103'

def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    source_rows=list(csv.DictReader(SOURCE.open(encoding='utf-8'),delimiter='\t'))
    records=[];issues=[];seen=set();analysis=[]
    def norm(s): return s.strip().replace('–','-').replace('’',"'")
    for row in source_rows:
        key=(row['nome_pdf'],int(row['pagina_risposte']))
        if key in seen: raise ValueError(f'Duplicate PDF/page: {key}')
        seen.add(key)
        identity=f"PISA-LUCCA-2026-{Path(key[0]).stem}-P{key[1]:03d}"
        r=dict(id=identity,city='Lucca',kit='Pisa',event=EVENT,source=f'{key[0]}#page={key[1]}',answers={},originals={},reviewed={},issues={},notes={})
        for q in QUESTIONS:
            original=row[q.lower()].strip();r['originals'][q]=original
            if original=='NON_RISPOSTO': value=None
            elif q=='Q2':
                readable=re.sub(r'\[[^\]]*\]','',original).strip()
                value=original if readable else 'DA VERIFICARE'
                if '[' in original:r['notes'][q]='Trascrizione parzialmente o totalmente illeggibile; annotazioni editoriali escluse dalle parole.'
            else:
                choices={norm(label):i for i,label in enumerate(OPTIONS[q])}
                value=choices.get(norm(original),'DA VERIFICARE')
            pending=value=='DA VERIFICARE'
            r['answers'][q]=value;r['reviewed'][q]=not pending
            if pending:
                r['issues'][q]=original
                issues.append([identity,key[0],key[1],q,original,'',''])
        records.append(r)
        analysis.append([identity,*[999 if v is None or v=='DA VERIFICARE' else v.upper() if q=='Q2' else v for q,v in r['answers'].items()],'Lucca','Pisa'])
    assert len(records)==482
    dataset=dict(version=1,event=EVENT,records=records,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),status='Risposte dubbie conservate, non risolte automaticamente')
    export_dataset=json.loads(json.dumps(dataset))
    for rec in export_dataset['records']:
        for q in rec['issues']:rec['answers'][q]=None
    from hepscape.schema import validate
    validate(export_dataset)
    (ROOT/'data/LCG2026/questionari.json').write_text(json.dumps(export_dataset,ensure_ascii=False,indent=2)+'\n')
    with (ROOT/'data/LCG2026/revisione.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['ID','nome_pdf','pagina_risposte','domanda','originale','correzione','confermato']);w.writerows(issues)
    old=[];raw=[];provenance=[]
    for path in [ROOT/'data/ern2026/questionari.xlsx',ROOT/'data/LIC2026/questionari.xlsx']:
        rows=read_workbook(path);old.extend(rows)
        wb=load_workbook(path,read_only=True,data_only=False)
        coded=wb['Dati codificati'];header=list(next(coded.iter_rows(min_row=6,max_row=6,values_only=True)))
        codedrows=[list(x[:15]) for x in coded.iter_rows(min_row=7,values_only=True) if x[0]]
        rawsheet=wb['Risposte originali'];rawhdr=list(next(rawsheet.iter_rows(values_only=True)))
        raw.extend([list(x[:19]) for x in rawsheet.iter_rows(min_row=2,values_only=True) if x[0]])
        if 'previous' not in locals():previous=[];meta=[[coded.cell(i,j).value for j in range(1,16)] for i in [2,3]]
        previous.extend(codedrows);wb.close()
        provenance.append(dict(path=str(path.relative_to(ROOT)),questionnaires=len(rows),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    codedrows=[]
    for r in records:
        codedrows.append([r['id'],*[999 if v is None else v.upper() if q=='Q2' else v for q,v in r['answers'].items()],r['city'],r['kit'],EVENT])
        notes='\n'.join([f'{q}: {v}' for q,v in r['issues'].items()]+[f'{q}: {v}' for q,v in r['notes'].items()])
        raw.append([r['id'],*r['originals'].values(),notes,r['source'],'Lucca','Pisa','Da verificare' if r['issues'] else 'Trascrizione fornita',dataset['source_sha256'],EVENT])
    allrows=old+analysis
    assert len(allrows)==920 and len({r[0] for r in allrows})==920
    payload=dict(headers=header,rawheaders=rawhdr,metadata=meta,coded=previous+codedrows,raw=raw,issues=issues,lucca_analysis=analysis,analysis=allrows,provenance=provenance,stats=dict(total=920,lucca=482,pending_cells=len(issues),pending_sheets=len({x[0] for x in issues}),pending_by_question=dict(Counter(x[3] for x in issues)),blank_by_question={q:sum(r['answers'][q] is None for r in records) for q in QUESTIONS}))
    (OUT/'payload.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2))
    print(json.dumps(payload['stats'],ensure_ascii=False))
    return payload

def reports(p, *, overall_only=False):
    from hepscape.plots import generate
    note=f"ANALISI PROVVISORIA: Lucca contiene {p['stats']['pending_cells']} risposte non interpretabili in {p['stats']['pending_sheets']} schede. Sono escluse solo dalla domanda interessata, senza scartare le altre risposte della scheda. Nel workbook 999 indica solo NON_RISPOSTO; DA VERIFICARE resta distinto. Nel solo array di analisi entrambi sono esclusi. Le tavole dei mancanti includono risposte vuote e non interpretabili: il dettaglio distinto è nel manifest e in revisione.csv. Per Q2 sono conservate le parti leggibili, escludendo le annotazioni editoriali. La trascrizione è fornita dall'utente e non è stata ricontrollata sui PDF."
    outputs=[(ROOT/'reports/complessivo',p['analysis'],'Tutti i dati integrati - provvisorio',None,None),(ROOT/'kits/pisa/lucca/LCG2026',p['lucca_analysis'],'Lucca Comics & Games 2026 - provvisorio','Pisa','Lucca')]
    if overall_only: outputs=outputs[:1]
    for out,rows,event,kit,city in outputs:
        generate(ROOT/'outputs/lucca-20261103/questionari_completi.xlsx',out,event,kit=kit,city=city,compare_kits=False,compare_cities=False,source_description='Workbook integrato; fonti ERN2026, LIC2026 e trascrizione Lucca LCG2026',data_rows=rows,exclusion_note=note)
        m=out/'manifest.json';d=json.loads(m.read_text());d.update(lucca_validation=p['stats'],sources=p['provenance']+[dict(path='data/LCG2026/trascrizione_originale.tsv',questionnaires=482)],provisional=True);m.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    if '--reports' in sys.argv:reports(json.loads((OUT/'payload.json').read_text()))
    else:prepare()
