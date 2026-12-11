// node build.js spec.json out.docx — Nassaq letterhead Arabic RTL report (editable Word)
const fs=require('fs');const D=require('docx');
const {Document,Packer,Paragraph,TextRun,ImageRun,Table,TableRow,TableCell,WidthType,ShadingType,BorderStyle,AlignmentType,VerticalAlign,
  Header,PageBreak,LevelFormat,HorizontalPositionRelativeFrom,VerticalPositionRelativeFrom,HorizontalPositionAlign,TextWrappingType}=D;
const spec=JSON.parse(fs.readFileSync(process.argv[2]));const OUT=process.argv[3];
const RED='C00000',PEACH='FBE4D5',BORDER='E6B9B8',FONT={ascii:'Almarai',hAnsi:'Almarai',cs:'Almarai',eastAsia:'Almarai'};
const PAGE_W=11906,PAGE_H=16838,MAR={top:2650,bottom:2150,left:1050,right:1050},CW=PAGE_W-MAR.left-MAR.right;
const run=(t,o={})=>new TextRun({text:t,font:FONT,rightToLeft:true,size:o.size||21,bold:!!o.b,color:o.c||'1F1F1F'});
// markup: [[r:..]] red bold · [[g:..]] green bold · [[b:..]] bold
function runs(s,base={}){
  if(s==null) return [run('',base)];
  if(Array.isArray(s)) return s.flatMap(x=>runs(x,base));
  if(typeof s==='object') return runs(String(s.t??''),{...base,c:s.c?s.c:base.c,b:s.b||base.b});
  const out=[];const re=/\[\[(r|g|b):([\s\S]*?)\]\]/g;let i=0,m;
  while((m=re.exec(s))){ if(m.index>i) out.push(run(s.slice(i,m.index),base));
    out.push(run(m[2],{...base,b:true,c:m[1]==='r'?RED:m[1]==='g'?'2E7D32':base.c})); i=re.lastIndex; }
  if(i<s.length) out.push(run(s.slice(i),base));
  return out.length?out:[run('',base)];
}
const P=(children,o={})=>new Paragraph({bidirectional:true,children,alignment:o.align,spacing:{before:o.before??0,after:o.after??120,line:o.line??300},keepNext:o.keepNext,numbering:o.numbering});
const bd={style:BorderStyle.SINGLE,size:4,color:BORDER};const borders={top:bd,bottom:bd,left:bd,right:bd};
function cell(c,w,o){
  const isText=o.first;const fill=o.head?RED:o.fill;
  const base=o.head?{c:'FFFFFF',b:true,size:o.fs}:{size:o.fs,b:o.bold};
  return new TableCell({width:{size:w,type:WidthType.DXA},borders,shading:fill?{fill,type:ShadingType.CLEAR,color:'auto'}:undefined,
    margins:{top:70,bottom:70,left:110,right:110},verticalAlign:VerticalAlign.CENTER,columnSpan:o.span,
    children:[P(runs(c,base),{after:0,line:276,align:(isText&&!o.head)?undefined:AlignmentType.CENTER})]});
}
function table(b){
  const ws=b.widths.map(p=>Math.round(CW*p/100));ws[ws.length-1]+=CW-ws.reduce((a,x)=>a+x,0);
  const fs=Math.round((b.fs||10)*2);const rows=[new TableRow({tableHeader:true,cantSplit:true,children:b.head.map((h,j)=>cell(h,ws[j],{head:true,fs,first:j===0}))})];
  let k=0;
  b.rows.forEach((r,i)=>{
    if(r&&r.sec){rows.push(new TableRow({cantSplit:true,children:[cell({t:r.sec,c:RED,b:true},CW,{fill:'F2DCDB',fs,span:ws.length,first:true})]}));return;}
    const tot=b.total&&i===b.rows.length-1;const fill=tot?'F8CBAD':(k++%2?PEACH:undefined);
    rows.push(new TableRow({cantSplit:true,children:r.map((c,j)=>cell(c,ws[j],{fill,fs,first:j===0,bold:tot}))}));
  });
  return new Table({visuallyRightToLeft:true,width:{size:CW,type:WidthType.DXA},columnWidths:ws,rows});
}
function pngSize(f){const b=fs.readFileSync(f);return [b.readUInt32BE(16),b.readUInt32BE(20)];}
function image(b){
  const f=__dirname+'/'+b.file;const [w,h]=pngSize(f);const wpx=Math.round(b.w_cm*37.8),hpx=Math.round(wpx*h/w);
  const img=new ImageRun({type:'png',data:fs.readFileSync(f),transformation:{width:wpx,height:hpx},
    floating:{horizontalPosition:{relative:HorizontalPositionRelativeFrom.MARGIN,align:HorizontalPositionAlign.CENTER},
      verticalPosition:{relative:VerticalPositionRelativeFrom.PARAGRAPH,offset:0},wrap:{type:TextWrappingType.NONE},behindDocument:false,allowOverlap:true,lockAnchor:false,layoutInCell:true,zIndex:5},
    altText:{title:'رسم توضيحي',description:'رسم توضيحي — يمكن تحريكه',name:b.file}});
  // empty anchor paragraph reserving the image height (image floats in front of text and can be moved)
  return [new Paragraph({bidirectional:true,children:[img],spacing:{before:60,after:hpx*15+160,line:240}})];
}
const kids=[];
for(const b of spec.blocks){
  if(b.type==='title'){
    for(const [t,k] of b.lines){
      const o={t:{size:40,b:true,c:RED},s:{size:26,b:true},r:{size:26,c:RED},d:{size:20,c:'595959'}}[k];
      kids.push(P(runs(t,o),{align:AlignmentType.CENTER,after:k==='t'?160:90}));
    }
    kids.push(P([run('')],{after:120}));
  } else if(b.type==='h') kids.push(P(runs(b.text,{size:27,b:true,c:RED}),{before:240,after:160,keepNext:true}));
  else if(b.type==='p') kids.push(P(runs(b.text,b.heading?{size:24,b:true,c:RED}:{size:b.small?19:21}),{before:b.heading?200:60,after:b.heading?120:100,keepNext:!!b.heading,line:b.small?290:320}));
  else if(b.type==='bullets') b.items.forEach(t=>kids.push(P(runs(t,{size:21}),{numbering:{reference:'bul',level:0},after:110,line:320})));
  else if(b.type==='table'){kids.push(table(b));kids.push(P([run('')],{after:80}));}
  else if(b.type==='img') kids.push(...image(b));
  else if(b.type==='break') kids.push(new Paragraph({bidirectional:true,children:[new PageBreak()]}));
  else if(b.type==='sign'){kids.push(P([run('')],{after:400}));kids.push(P(runs('[[r:نسق لحلول الأعمال والتشغيل]]',{size:22}),{align:AlignmentType.CENTER}));}
}
const lh=fs.readFileSync(__dirname+'/img-000.jpg');
const bg=new ImageRun({type:'jpg',data:lh,transformation:{width:794,height:1123},
  floating:{horizontalPosition:{relative:HorizontalPositionRelativeFrom.PAGE,offset:0},verticalPosition:{relative:VerticalPositionRelativeFrom.PAGE,offset:0},
    wrap:{type:TextWrappingType.NONE},behindDocument:true,allowOverlap:true,lockAnchor:true},altText:{title:'ورق نسق المعتمد',description:'ورق نسق المعتمد',name:'letterhead'}});
const doc=new Document({creator:'نسق لحلول الأعمال والتشغيل',title:'حباق — التقرير المالي والتشغيلي 1-10 ديسمبر 2026',
  styles:{default:{document:{run:{font:FONT,size:21,rightToLeft:true},paragraph:{bidirectional:true}}}},
  numbering:{config:[{reference:'bul',levels:[{level:0,format:LevelFormat.BULLET,text:'•',alignment:AlignmentType.START,style:{paragraph:{indent:{start:500,hanging:300}},run:{color:RED,font:FONT}}}]}]},
  sections:[{properties:{page:{size:{width:PAGE_W,height:PAGE_H},margin:{...MAR,header:300,footer:300}}},
    headers:{default:new Header({children:[new Paragraph({children:[bg]})]})},children:kids}]});
Packer.toBuffer(doc).then(b=>{fs.writeFileSync(OUT,b);console.log('ok',OUT,b.length)});
