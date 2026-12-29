"""Render the electrical drawing primitives in A3 TechDraw template coordinates (mm)."""
from pathlib import Path
from xml.etree import ElementTree as ET
import draft

VENDOR = 'https://www.freecad.org/wiki/index.php?title=Svg_Namespace'
OUTPUT = draft.tmp / 'FreeCAD'
OUTPUT.mkdir(exist_ok=True,parents=True)
ET.register_namespace('freecad', VENDOR)


def number(n):
    return ('%.5f'%n).rstrip('0').rstrip('.') or '0'


def xy(x,y):
    return number(x)+','+number(y)


def stroke(col,w,dash=False,fill=None):
    attrs={'stroke':col if w else 'none','stroke-width':number(w),'fill':fill or 'none'}
    if dash:
        attrs['stroke-dasharray']='2.5,1.4'
    return attrs


class TechPage(draft.Page):
    def __init__(self, c, *args, **kw):
        super().__init__(c, dxf=False)
        self.svg=ET.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','id':'sheet','width':'420mm','height':'297mm','viewBox':'0 0 420 297','version':'1.1'})
        self.edits=0

    def line(self,x,y,x2,y2,col=draft.wire,w=.35,dash=False,layer='WIRE'):
        super().line(x,y,x2,y2,col,w,dash,layer)
        if abs(x-x2)+abs(y-y2) < .001:
            return
        ET.SubElement(self.svg,'line',{'x1':number(x),'y1':number(y),'x2':number(x2),'y2':number(y2),**stroke(col,w,dash)})

    def path(self,pts,col=draft.wire,w=.35,dash=False,layer='WIRE',close=False,fill=None):
        super().path(pts,col,w,dash,layer,close,fill)
        ET.SubElement(self.svg,'polygon' if close else 'polyline',{'points':' '.join(xy(x,y) for x,y in pts),**stroke(col,w,dash,fill)})

    def circ(self,x,y,r,col=draft.ink,w=.35,fill=draft.white,layer='SYMBOL',dash=False):
        super().circ(x,y,r,col,w,fill,layer,dash)
        ET.SubElement(self.svg,'circle',{'cx':number(x),'cy':number(y),'r':number(r),**stroke(col,w,dash,fill)})

    def text(self,x,y,st,s=3.65,col=draft.ink,a='l',b=False,limit=None,font=None):
        super().text(x,y,st,s,col,a,b,limit,font)
        st=str(st)
        font=font or ('b' if b else 'm')
        width=draft.pdfmetrics.stringWidth(st,font,s)
        if limit and width>limit:
            s*=limit/width
        family='Consolas' if font=='num' else 'Microsoft YaHei'
        align={'l':'start','r':'end','c':'middle'}[a]
        weight='bold' if b or font=='b' else 'normal'
        style=f'fill:{col};font-family:{family};font-weight:{weight};font-size:{number(s)}px;text-anchor:{align};stroke:none'
        attr={'x':number(x),'y':number(y+s*.34),'style':style}
        if y==280:
            field={16:'Project',157:'SheetTitle',262:'Controller',330:'Station',378:'SheetCode'}[x]
            attr['{'+VENDOR+'}editable']=field
            attr['id']=field+'_value'
            self.edits+=1
        e=ET.SubElement(self.svg,'text',attr)
        if y==280:
            ET.SubElement(e,'tspan').text=st
        else:
            e.text=st

    def save(self):
        super().save()
        assert self.edits==5 and self.code in ('E01','E02','E03','F01')
        ET.ElementTree(self.svg).write(OUTPUT/(self.code+'.svg'),encoding='UTF-8',xml_declaration=True)
        print(self.code,len(self.svg),'drawing elements,',self.edits,'editable fields')


if __name__=='__main__':
    # The same four drawing routines supply the PDF, DXF and SVG coordinates.
    draft.Page=TechPage
    draft.cad=OUTPUT
    import circuit

