import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const p=JSON.parse(await fs.readFile(`${root}/work/lucca-20261103/payload.json`,'utf8'));
const wb=Workbook.create();
function sheet(name,rows,headerRow,widths){
 const s=wb.worksheets.add(name);s.showGridLines=false;
 const n=rows.length,c=rows[0].length;
 s.getRangeByIndexes(0,0,n,c).values=rows.map(row=>row.map(v=>typeof v==='string'&&v.startsWith('=')?"'"+v:v));
 s.getRangeByIndexes(0,0,n,c).format.font={name:'Calibri',size:11,color:'#18304F'};
 s.getRangeByIndexes(0,0,n,c).format.wrapText=true;
 s.getRangeByIndexes(0,0,n,c).format.verticalAlignment='top';
 s.getRangeByIndexes(0,0,n,c).format.rowHeight=42;
 for(let j=0;j<c;j++)s.getRangeByIndexes(0,j,n,1).format.columnWidth=widths[j]||24;
 s.getRangeByIndexes(headerRow,0,1,c).format={fill:'#234A8C',font:{bold:true,color:'#FFFFFF'},rowHeight:30};
 s.freezePanes.freezeRows(headerRow+1);s.freezePanes.freezeColumns(1);
 const table=s.tables.add(s.getRangeByIndexes(headerRow,0,n-headerRow,c),true,`Table${name.replace(/[^a-z]/gi,'')}`);
 return s;
}
const title=['HEPscape! - 920 questionari integrati (482 Lucca, kit Pisa)'];
const meta=p.metadata.map(x=>x.map(v=>v??''));
meta[1]=meta[1].map((v,i)=>i>=1&&i<=11?v+'\nDA VERIFICARE = risposta non interpretabile':v);
const codedRows=[title,...meta,['Analisi provvisoria: 40 celle da verificare in 31 schede di Lucca. Nessuna risposta ambigua è stata scelta automaticamente.'],['Fonti: ERN2026, LIC2026, data/LCG2026/trascrizione_originale.tsv'],p.headers,...p.coded].map(r=>Array.from({length:15},(_,i)=>r[i]??null));
const s=sheet('Dati codificati',codedRows,5,[48,24,58]);
s.getRange('A1:O1').merge();s.getRange('A4:O4').merge();s.getRange('A5:O5').merge();
s.getRange('A1').values=[[title[0]]];s.getRange('A4').values=[[codedRows[3][0]]];s.getRange('A5').values=[[codedRows[4][0]]];
s.getRange('A1:O1').format={fill:'#234A8C',font:{bold:true,color:'#FFFFFF',size:16},rowHeight:36};
s.getRange('A2:O2').format.rowHeight=112;s.getRange('A3:O3').format.rowHeight=190;
s.getRange('A4:O4').format={fill:'#FFF1D6',rowHeight:36};s.getRange('A5:O5').format.rowHeight=30;
s.getRange('B7:L926').conditionalFormats.add('containsText',{text:'DA VERIFICARE',format:{fill:'#FFE3B2',font:{bold:true}}});
s.getRange('B7:L926').conditionalFormats.add('cellIs',{operator:'equal',formula:999,format:{fill:'#E8F1DC'}});
const raw=sheet('Risposte originali',[p.rawheaders,...p.raw],0,[48,28,65,28,28,28,28,24,24,25,25,25,70,52,20,20,26,35,32]);
const rev=sheet('Da verificare',[['ID','PDF','Pagina','Domanda','Risposta originale','Correzione','Confermato'],...p.issues],0,[50,45,10,12,66,35,16]);
rev.getRange('E2:E41').format.fill='#FFF1D6';rev.getRange('F2:G41').format.fill='#E8F1DC';
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:"'Dati codificati'!A444:O447",include:'values',tableMaxRows:4,tableMaxCols:5})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:10},summary:'Formula errors'})).ndjson);
await fs.mkdir(`${root}/outputs/lucca-20261103`,{recursive:true});
for(const [name,range,file] of [['Dati codificati','A1:D8','workbook-coded.png'],['Risposte originali','A1:D5','workbook-originals.png'],['Da verificare','B1:G7','workbook-review.png']]){
 const blob=await wb.render({sheetName:name,range,scale:1.5});await fs.writeFile(`${root}/work/lucca-20261103/${file}`,new Uint8Array(await blob.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(`${root}/outputs/lucca-20261103/questionari_completi.xlsx`);
console.log('Workbook exported: 920 rows');
