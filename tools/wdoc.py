from base import *
from docx import Document
from docx.shared import Pt,Cm,RGBColor,Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH as AP,WD_TAB_ALIGNMENT as TA,WD_TAB_LEADER as TL,WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_ALIGN_VERTICAL,WD_ROW_HEIGHT_RULE
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
IN='172534';MUTED='405263';TURQ='155A60';INV='FFFFFF';BLACK='000000'
def x(tag,**kv):
 el=OxmlElement('w:'+tag)
 for k,v in kv.items():el.set(qn('w:'+k),str(v))
 return el
def font(r,size=12,cn='宋体',en='Times New Roman',bold=False,color=BLACK):
 r.font.name=en;r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(color);r.font.bold=bold
 rp=r._element.get_or_add_rPr()
 fs=rp.rFonts
 for k in ['asciiTheme','eastAsiaTheme','hAnsiTheme','cstheme']:
  if qn('w:'+k) in fs.attrib:del fs.attrib[qn('w:'+k)]
 fs.set(qn('w:eastAsia'),cn);fs.set(qn('w:cs'),en)
 return r
def setp(p,before=0,after=0,line=18,indent=0,align=AP.LEFT,keep=False,next=False):
 f=p.paragraph_format
 f.space_before=Pt(before);f.space_after=Pt(after);f.line_spacing=Pt(line)
 f.first_line_indent=Pt(indent);f.alignment=align;f.keep_together=keep;f.keep_with_next=next;f.widow_control=True
 pr=p._p.get_or_add_pPr();pr.append(x('snapToGrid',val='0'))
 return p
def init(title,header,cover=True):
 d=Document()
 sec=d.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Mm(25);sec.header_distance=Mm(13);sec.footer_distance=Mm(13)
 sec.different_first_page_header_footer=cover
 d.core_properties.author='miluu2333';d.core_properties.title=title;d.core_properties.subject='电气控制与PLC课程设计';d.core_properties.keywords='天塔之光, S7-1200, TIA Portal V13, 组态王'
 for k,n,cn,b in [('Normal',12,'宋体',False),('Title',28,'楷体',True),('Heading 1',16,'黑体',True),('Heading 2',13,'黑体',False),('Heading 3',12,'黑体',False),('Caption',10.5,'宋体',False),('Header',9,'宋体',False),('Footer',9,'宋体',False)]:
  st=d.styles[k];font(st,n,cn,bold=b)
  st.font.italic=False
  for z in st.element.xpath('./w:pPr/w:pBdr'):z.getparent().remove(z)
  st.paragraph_format.space_after=Pt(4);st.paragraph_format.space_before=Pt(0);st.paragraph_format.line_spacing=Pt(20)
 st=d.styles.add_style('表内正文',WD_STYLE_TYPE.PARAGRAPH);st.base_style=d.styles['Normal'];font(st,10.5,'宋体')
 st=d.styles.add_style('附录代码',WD_STYLE_TYPE.PARAGRAPH);st.base_style=d.styles['Normal'];font(st,9,'宋体','Consolas')
 h=sec.header.paragraphs[0];setp(h,line=14);h.style='Header'
 h.paragraph_format.tab_stops.clear_all()
 hp=h._p.get_or_add_pPr()
 # 自定义页眉，规避主题中预置的制表位置
 h.style='Normal';h.paragraph_format.tab_stops.add_tab_stop(Mm(159),TA.RIGHT)
 font(h.add_run(header+'\t天塔之光的系统设计'),9,'宋体',color=MUTED)
 f=sec.footer.paragraphs[0];f.style='Normal';setp(f,line=14,align=AP.CENTER)
 ru=font(f.add_run(),9.5,'宋体',color=MUTED)
 ru._r.append(x('fldChar',fldCharType='begin'));ins=x('instrText');ins.text=' PAGE ';ru._r.append(ins)
 ru._r.append(x('fldChar',fldCharType='separate'));ru._r.append(x('fldChar',fldCharType='end'))
 d.settings.element.append(x('updateFields',val='true'))
 return d
class Paper:
 def __init__(self,title,header='电气控制与 PLC 课程设计　　学习参考',cover=True):
  self.d=init(title,header,cover)
 def par(self,s='',size=12,before=0,after=5,line=20,indent=24,cn='宋体',bold=False,color=BLACK,align=AP.JUSTIFY,style='Normal',next=False,keep=False,br=False,en='Times New Roman'):
  p=self.d.add_paragraph(style=style)
  setp(p,before,after,line,indent,align,keep,next)
  if br:p.paragraph_format.page_break_before=True
  if s:font(p.add_run(s),size,cn,en,bold,color)
  return p
 def head(self,s,br=True):
  return self.par(s,16,0 if br else 6,9,26,0,'黑体',True,BLACK,AP.LEFT,'Heading 1',True,True,br)
 def sub(self,s):
  return self.par(s,13,6,4,21,0,'黑体',False,BLACK,AP.LEFT,'Heading 2',True,True)
 def cap(self,s,top=False,br=False):
  return self.par(s,10.5,4 if top else 2,5,15,0,'宋体',False,IN,AP.CENTER,'Caption',top,True,br)
 def small(self,s,next=False):
  return self.par(s,10.5,4,5,16,0,'宋体',False,MUTED,AP.LEFT,next=next)
 def fig(self,file,caption,w=158,br=False):
  p=self.par('',indent=0,line=14,after=1,before=4,align=AP.CENTER,next=True,br=br)
  p.paragraph_format.line_spacing=1.0
  shape=p.add_run().add_picture(str(tmp/file),width=Mm(w));shape._inline.docPr.set('descr',caption)
  if caption:self.cap(caption)
 def table(self,rows,widths,fs=10.5,height=8,pad=28,left=(),right=(),highlight=(),line=None):
  assert sum(widths)<=160.1 and all(len(y)==len(widths) for y in rows)
  tb=self.d.add_table(rows=len(rows),cols=len(widths));tb.autofit=False;tb.alignment=WD_TABLE_ALIGNMENT.CENTER
  pr=tb._tbl.tblPr
  for z in pr.findall(qn('w:tblW')):pr.remove(z)
  pr.append(x('tblW',w=round(sum(widths)*56.69),type='dxa'))
  borders=x('tblBorders')
  for tag in ['top','left','bottom','right','insideH','insideV']:
   borders.append(x(tag,val='single',sz='5' if tag in ('top','bottom') else '4',color='ACB9C4' if tag in ('top','bottom') else 'D9DEE4'))
  pr.append(borders)
  m=x('tblCellMar')
  for tag,val in [('top',pad),('bottom',pad),('left',66),('right',66)]:m.append(x(tag,w=val,type='dxa'))
  pr.append(m)
  for col,w in zip(tb.columns,widths):col.width=Mm(w)
  for i,(rr,row) in enumerate(zip(tb.rows,rows)):
   rr.height=Mm(height);rr.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
   rp=rr._tr.get_or_add_trPr();rp.append(x('cantSplit'))
   if i==0:rp.append(x('tblHeader',val=1))
   for j,(c,s,w) in enumerate(zip(rr.cells,row,widths)):
    c.width=Mm(w);c.vertical_alignment=WD_ALIGN_VERTICAL.CENTER
    cp=c._tc.get_or_add_tcPr()
    bg='DAE5EE' if i==0 else 'E4F2F1' if i in highlight else 'F3F6F8' if i%2==0 else 'FFFFFF'
    cp.append(x('shd',val='clear',fill=bg))
    p=c.paragraphs[0];p.style='表内正文'
    setp(p,0,0,line or fs+4,0,AP.LEFT if j in left else AP.RIGHT if j in right else AP.CENTER,True,i==0)
    font(p.add_run(str(s)),fs,'黑体' if i==0 else '宋体',bold=i==0,color=IN if i==0 else BLACK)
  return tb
 def ref(self,index,txt,url=''):
  p=self.par('',10.5,0,5,16,0,align=AP.LEFT)
  p.paragraph_format.left_indent=Pt(19);p.paragraph_format.first_line_indent=Pt(-19)
  font(p.add_run(f'[{index}]  '+txt),10.5)
  if url:
   link=OxmlElement('w:hyperlink');link.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
   a=OxmlElement('w:r');rp=x('rPr');rp.append(x('rFonts',ascii='Times New Roman',eastAsia='宋体'));rp.append(x('color',val=TURQ));rp.append(x('sz',val='20'));rp.append(x('u',val='single'));a.append(rp);t=x('t');t.text=' 在线原文';a.append(t);link.append(a);p._p.append(link)
 def save(self,file):self.d.save(file);print(file)

