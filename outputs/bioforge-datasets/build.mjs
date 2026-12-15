import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const out=process.argv[2];
const runtime=path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs');
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(runtime));
const d=JSON.parse(await fs.readFile(path.join(out,'datasets.json'),'utf8'));
const old=JSON.parse((await fs.readFile(path.join(out,'../bioforge-literature/data.json'),'utf8')).replace(/^\uFEFF/,''));
const wb=Workbook.create();
function sheet(name,headers,rows,widths){
 const s=wb.worksheets.add(name);s.showGridLines=false;
 const n=headers.length, end=String.fromCharCode(64+n), last=rows.length+1;
 s.getRange(`A1:${end}${last}`).values=[headers,...rows];
 s.getRange(`A1:${end}${last}`).format.wrapText=true;
 s.getRange(`A1:${end}${last}`).format.verticalAlignment='top';
 s.getRange(`A1:${end}1`).format.fill='#213547';s.getRange(`A1:${end}1`).format.font.color='#FFFFFF';s.getRange(`A1:${end}1`).format.font.bold=true;s.getRange(`A1:${end}1`).format.rowHeight=34;
 s.getRange(`A2:${end}${last}`).format.rowHeight=85;
 for(let i=0;i<n;i++)s.getRange(`${String.fromCharCode(65+i)}:${String.fromCharCode(65+i)}`).format.columnWidth=widths[i]||40;
 for(let i=2;i<=last;i++)if(i%2===0)s.getRange(`A${i}:${end}${i}`).format.fill='#EEF2F5';
 s.freezePanes.freezeRows(1);s.freezePanes.freezeColumns(2);
 s.tables.add(`A1:${end}${last}`,true,name.replace(/ /g,'')+'Table');return s;
}
const s=sheet('Datasets',['Dataset ID','Dataset / accession','Category','Organism','Data contents','Dataset access link','Supporting paper','Paper DOI','Paper link','Summary / BioForge use','Limitations','Formats','Access / license note','Paper status','Reference in archive','Evidence source'],d.map(x=>[x.id,x.name,x.type,x.organism,x.content,x.dataset_url,x.title,x.doi,x.paper_url,x.summary,x.limitation,x.format,x.license,x.pdf_status,x.id+' reference.html',x.source]),[10,36,26,23,44,45,64,36,45,52,57,28,44,42,25,45]);
const papers=[...new Map(d.map(x=>[x.doi==='Not verified'?x.title:x.doi,x])).values()];
sheet('Dataset papers',['Paper ID','Title','Authors','Year','DOI','Paper link','Summary','Limitations relative to BioForge','Full text / record source','PDF status'],papers.map((x,i)=>['DP'+String(i+1).padStart(2,'0'),x.title,x.authors,x.year,x.doi,x.paper_url,x.summary,x.limitation,x.source,x.pdf_status]),[11,72,28,10,38,46,57,60,46,44]);
sheet('Earlier literature',['ID','Area','Title','Year','Authors','Venue','DOI','Paper link','Summary','Limitations','PDF status','Previous link shortcut'],old,[8,25,68,10,28,32,38,46,57,60,43,58]);
const notes=wb.worksheets.add('Read me');notes.showGridLines=false;
const n=[['BioForge dataset and literature collection','12 December 2026'],['Dataset resources / accessions',d.length],['Distinct supporting paper or record entries',papers.length],['Earlier literature references',old.length],['PDF files downloaded',0],['Download outcome','DNS/network restrictions prevented binary downloads. ZIP contains reference pages and manifest, with no original paper PDFs.'],['Links in Excel','Dataset and paper cells are clickable. Archive links open the named reference HTML after extracting the ZIP beside this workbook.'],['Nature of data','Models and databases are distinguished from experimental measurements. The dataset files themselves have not been downloaded.'],['Limitations','Written as analytical assessments relative to BioForge, not necessarily author-stated limitations. Full papers were not read in this run.'],['Metadata','Author lists are abbreviated. One Zenodo model record has an unverified paper DOI and is explicitly marked. Earlier literature is carried forward from the previous survey.'],['Versioning','Pin model releases and data versions before analysis. Yeast8 and Yeast9 are separate versions within a continuing repository.'],['Shared study accessions','GSE94117, GSE67402, PXD005721, PXD002140 and T8/UG3TUR belong to related experiments described by Caglar et al.; avoid train/test leakage.'],['Access terms','Public visibility does not establish a particular reuse license. Check the dataset record before redistribution.'],['Suggested starting set','iML1515 for simulation, CeCaFDB for flux validation, PXD000498 for protein abundance, and MetaNetX for identifier harmonization.']];
notes.getRange('A1:B14').values=n;notes.getRange('A1:B14').format.wrapText=true;notes.getRange('A1:A14').format.columnWidth=39;notes.getRange('B1:B14').format.columnWidth=108;notes.getRange('A1:B14').format.rowHeight=45;notes.getRange('A1:B1').format.font.bold=true;
for(let i=0;i<d.length;i++){let r=i+2;for(const [col,url] of [['F',d[i].dataset_url],['I',d[i].paper_url],['P',d[i].source]])s.getRange(col+r).formulas=[[`=HYPERLINK("${url}","Open source")`]];s.getRange('O'+r).formulas=[[`=HYPERLINK("references/${d[i].id} reference.html","${d[i].id} reference")`]];}
wb.recalculate();
await(await SpreadsheetFile.exportXlsx(wb)).save(path.join(out,'BioForge_Datasets_and_Papers.xlsx'));
for(const [name,range,file] of [['Datasets','A1:E5','datasets-preview.png'],['Dataset papers','A1:D5','papers-preview.png']]){const p=await wb.render({sheetName:name,range,format:'png'});await fs.writeFile(path.join(out,file),new Uint8Array(await p.arrayBuffer()));}
console.log(JSON.stringify({datasets:d.length,paperEntries:papers.length,earlier:old.length}));
