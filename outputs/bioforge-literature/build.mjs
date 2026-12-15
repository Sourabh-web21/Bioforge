import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const dir=path.dirname(new URL(import.meta.url).pathname.replace(/^\/(?=[A-Z]:)/i,''));
const runtime=path.join(process.env.USERPROFILE,'.cache','codex-runtimes','codex-primary-runtime','dependencies','node','node_modules','@oai','artifact-tool','dist','artifact_tool.mjs');
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(runtime));
const output=process.argv[2];
const rows=JSON.parse((await fs.readFile(path.join(output,'data.json'),'utf8')).replace(/^\uFEFF/,''));
const wb=Workbook.create(), s=wb.worksheets.add('Literature review');
s.showGridLines=false;
s.getRange('A1:L1').merge();s.getRange('A1').values=[['BIOFORGE AI | Literature review']];
s.getRange('A1:L1').format.fill='#123C36';s.getRange('A1:L1').format.font.color='#FFFFFF';s.getRange('A1:L1').format.font.bold=true;s.getRange('A1:L1').format.rowHeight=30;
s.getRange('A2:L2').merge();s.getRange('A2').values=[['43 references | 11 Dec 2026 | Gaps are analytical assessments; preprints and incomplete author details are marked. Original PDFs unavailable due to network access.']];
s.getRange('A2:L2').format.rowHeight=28;s.getRange('A2:L2').format.font.italic=true;
const headers=['ID','Research area','Paper title','Year','Authors','Journal / venue','DOI','Paper link','Summary','Limitations / research gap','PDF status','Archive shortcut name'];
s.getRange('A4:L47').values=[headers,...rows];
const all=s.getRange('A4:L47');all.format.wrapText=true;all.format.verticalAlignment='center';
const widths=[7,24,66,9,24,30,38,45,56,61,32,65];
for(let i=0;i<widths.length;i++){let c=String.fromCharCode(65+i);s.getRange(c+':'+c).format.columnWidth=widths[i]}
s.getRange('A5:L47').format.rowHeight=65;
for(let i=5;i<=47;i++){if(i%2===0)s.getRange('A'+i+':L'+i).format.fill='#EAF3F0'}
const h=s.getRange('A4:L4');h.format.fill='#23675B';h.format.font.color='#FFFFFF';h.format.font.bold=true;h.format.rowHeight=32;
s.getRange('H5:H47').format.font.color='#1764AA';s.getRange('K5:K47').format.font.color='#9C3D10';
s.freezePanes.freezeRows(4);
wb.recalculate();
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(path.join(output,'BioForge_Research_Papers.xlsx'));
try{const preview=await wb.render({sheetName:'Literature review',range:'A4:F8',format:'png',scale:1});await fs.writeFile(path.join(output,'preview.png'),new Uint8Array(await preview.arrayBuffer()))}catch(e){console.log('Preview failed',e.message)}
console.log('Exported '+rows.length+' papers');
