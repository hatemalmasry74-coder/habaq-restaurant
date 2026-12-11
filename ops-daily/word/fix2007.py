# make docx-js output open in Word 2007: drop 2010+ attributes/settings, unique docPr ids, transitional numbering values
import zipfile,re,sys
src,dst=sys.argv[1],sys.argv[2];zin=zipfile.ZipFile(src);names=zin.namelist();nid=[100]
def uid(m):
    nid[0]+=1;return f'<wp:docPr id="{nid[0]}"'
out=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
order=['[Content_Types].xml']+[n for n in names if n!='[Content_Types].xml']
for n in order:
    if n.endswith('/'): continue
    d=zin.read(n)
    if n.endswith('.xml') or n.endswith('.rels'):
        s=d.decode('utf8')
        if n=='word/settings.xml': s=re.sub(r'<w:compat>.*?</w:compat>','',s)
        s=re.sub(r'(<wp:docPr[^>]*?) title="[^"]*"',r'\1',s)
        s=re.sub(r'<wp:docPr id="\d+"',uid,s)
        s=re.sub(r'(<w:ind[^>]*?) w:start=',r'\1 w:left=',s).replace('w:end=','w:right=') if 'w:ind' in s else s
        s=s.replace('w:val="start"','w:val="left"').replace('w:val="end"','w:val="right"')
        s=re.sub(r' w1[45]:[A-Za-z]+="[^"]*"','',s)
        d=s.encode('utf8')
    out.writestr(n,d)
out.close();print('fixed',dst)
