import pathlib,json,zipfile,html,csv,io
p=pathlib.Path(__file__).resolve().parent
d=json.loads((p/'datasets.json').read_text(encoding='utf-8'))
with zipfile.ZipFile(p/'BioForge_Dataset_Reference_Archive.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(p/'BioForge_Datasets_and_Papers.xlsx','BioForge_Datasets_and_Papers.xlsx')
    z.writestr('README.txt','BioForge dataset and literature catalogue. Created 12 December 2026.\n16 dataset resources/accessions; 14 distinct supporting paper or record entries; 43 earlier references in Excel.\n0 original PDF files downloaded. DNS/network restrictions blocked binary downloads.\nThe HTML files are reference cards, not full-text papers. Each includes summary, limitation, citation, DOI and source links.\nExtract the entire archive to preserve Excel links to references/.\nDataset files are not included. One Zenodo model record has an unverified paper DOI.\n')
    out=io.StringIO(); w=csv.writer(out);w.writerow(['Dataset ID','Dataset','Title','Authors','Year','DOI','Dataset URL','Paper URL','Summary','Limitations','PDF status'])
    for x in d:
        w.writerow([x[k] for k in ['id','name','title','authors','year','doi','dataset_url','paper_url','summary','limitation','pdf_status']])
        safe=html.escape
        body='<!doctype html><html lang="en"><meta charset="utf-8"><title>'+safe(x['id']+' '+x['title'])+'</title><style>body{font:17px/1.6 system-ui;max-width:960px;margin:48px auto;padding:24px;color:#213547}h1{line-height:1.2}.status{background:#fff2dc;padding:12px}</style><h1>'+safe(x['id']+' — '+x['title'])+'</h1>'
        body+='<p>'+safe(x['authors']+' ('+str(x['year'])+'). '+x['title']+'. DOI: '+x['doi'])+'</p>'
        body+='<p class="status">Reference card. No original paper PDF was downloaded.</p>'
        for label,key in [('Dataset','name'),('Summary / BioForge use','summary'),('Limitations relative to BioForge','limitation'),('Access / license','license'),('Download result','pdf_status')]:body+='<h2>'+label+'</h2><p>'+safe(x[key])+'</p>'
        for label,key in [('Dataset access','dataset_url'),('Paper / DOI','paper_url'),('Evidence / full-text record','source')]:body+='<p><a href="'+safe(x[key],quote=True)+'">'+label+'</a></p>'
        z.writestr('references/'+x['id']+' reference.html',body)
    z.writestr('dataset_and_paper_manifest.csv',out.getvalue())
    for pdf in (p/'papers').glob('*.pdf') if (p/'papers').exists() else []:z.write(pdf,'papers/'+pdf.name)
with zipfile.ZipFile(p/'BioForge_Dataset_Reference_Archive.zip') as z: assert z.testzip() is None;print('Archive verified:',len(z.namelist()),'files')
with zipfile.ZipFile(p/'BioForge_Datasets_and_Papers.xlsx') as z:
    assert z.testzip() is None
    xml=z.read('xl/worksheets/sheet1.xml').decode(); assert 'HYPERLINK' in xml
    print('Workbook ZIP structure and hyperlink formulas verified')
