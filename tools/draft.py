from base import *
import ezdxf, math, re
from ezdxf.enums import TextEntityAlignment as Align
from ezdxf import zoom
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor as H
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for alias,file in [('m','msyh.ttc'),('b','msyhbd.ttc'),('num','consola.ttf')]:
 pdfmetrics.registerFont(TTFont(alias,'C:/Windows/Fonts/'+file,subfontIndex=0))
ink='#132e46'; muted='#4a6376'; wire='#12506e'; light='#a4bbc8'; te='#007d7c'; red='#ab472b'; pale='#e6f4f2'; white='#ffffff';gold='#925611';gray='#f1f6f9'
class Page:
 def __init__(self,c=None,W=420,Ht=297,dxf=True):
  self.W=W;self.H=Ht
  self.c=c
  self.d=None
  if dxf:
   self.d=ezdxf.new('R2010',setup=True,units=4);self.msp=self.d.modelspace()
   self.d.styles.add('CN',font='msyh.ttc')
   for name,idx in [('OUTLINE',7),('POWER',1),('WIRE',5),('SIGNAL',4),('LABEL',7),('TERM',3),('GUIDE',8),('SYMBOL',7)]:
    self.d.layers.add(name,color=idx)
 def at(self,x,y):return x,self.H-y
 def pt(self,x,y):return x*mm,(self.H-y)*mm
 def style(self,col,w,dash=False):
  self.c.setStrokeColor(H(col));self.c.setLineWidth(w*mm);self.c.setDash([2.5*mm,1.4*mm] if dash else [])
 def attr(self,layer,w,dash=False):
  weights=[9,13,15,18,20,25,30,35,40,50,53,60,70,80,100]
  return dict(layer=layer,lineweight=min(weights,key=lambda v:abs(v-100*w)),linetype='DASHED' if dash else 'CONTINUOUS')
 def line(self,x,y,x2,y2,col=wire,w=.35,dash=False,layer='WIRE'):
  if abs(x-x2)+abs(y-y2)<.001:return
  self.style(col,w,dash);self.c.line(*self.pt(x,y),*self.pt(x2,y2))
  if self.d:self.msp.add_line(self.at(x,y),self.at(x2,y2),dxfattribs=self.attr(layer,w,dash))
 def path(self,pts,col=wire,w=.35,dash=False,layer='WIRE',close=False,fill=None):
  if close and pts[-1]!=pts[0]:pts=pts+[pts[0]]
  self.style(col,w,dash)
  if fill:self.c.setFillColor(H(fill))
  p=self.c.beginPath();p.moveTo(*self.pt(*pts[0]))
  for xy in pts[1:]:p.lineTo(*self.pt(*xy))
  if close:p.close()
  self.c.drawPath(p,stroke=1 if w else 0,fill=int(bool(fill)))
  if self.d and w:self.msp.add_lwpolyline([self.at(*xy) for xy in pts],dxfattribs=self.attr(layer,w,dash))
 def arrow(self,pts,col=wire,w=.36,dash=False):
  self.path(pts,col,w,dash,'SIGNAL');a,b=pts[-2:];theta=math.atan2(b[1]-a[1],b[0]-a[0])
  tri=[b]+[(b[0]-3.0*math.cos(theta+u),b[1]-3.0*math.sin(theta+u)) for u in (-.39,.39)]
  self.path(tri,col,.2,False,'SIGNAL',True,col)
 def rect(self,x,y,w,h,col=ink,lw=.32,fill=None,dash=False,layer='OUTLINE'):
  self.path([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col,lw,dash,layer,True,fill)
 def circ(self,x,y,r,col=ink,w=.35,fill=white,layer='SYMBOL',dash=False):
  self.style(col,w,dash)
  if fill:self.c.setFillColor(H(fill))
  self.c.circle(*self.pt(x,y),r*mm,stroke=1 if w else 0,fill=int(bool(fill)))
  if self.d and w:self.msp.add_circle(self.at(x,y),r,dxfattribs=self.attr(layer,w,dash))
 def text(self,x,y,st,s=3.65,col=ink,a='l',b=False,limit=None,font=None):
  st=str(st);font=font or ('b' if b else 'm')
  width=pdfmetrics.stringWidth(st,font,s)
  if limit and width>limit:s*=limit/width;width=limit
  self.c.setFillColor(H(col));self.c.setFont(font,s*mm)
  self.c.drawString((x-{'l':0,'c':.5,'r':1}[a]*width)*mm,(self.H-y-s*.34)*mm,st)
  if self.d:
   att=dict(layer='LABEL',style='CN',height=s*.75)
   self.msp.add_text(st,dxfattribs=att).set_placement(self.at(x,y),align={'l':Align.MIDDLE_LEFT,'c':Align.MIDDLE_CENTER,'r':Align.MIDDLE_RIGHT}[a])
 def dot(self,x,y,c=wire,r=.78):
  self.circ(x,y,r,c,.2,c,'TERM')
  if self.d:self.msp.add_solid([(x-r*.65,self.H-y-r*.65),(x+r*.65,self.H-y-r*.65),(x-r*.65,self.H-y+r*.65),(x+r*.65,self.H-y+r*.65)],dxfattribs={'layer':'TERM'})
 def terminal(self,x,y,r=1.2): self.circ(x,y,r,te,.38,white,'TERM')
 def lamp(self,x,y,r=4):
  self.circ(x,y,r,ink,.36,white)
  t=r*.7071
  for m in [-1,1]:self.line(x-t,y-m*t,x+t,y+m*t,ink,.33,layer='SYMBOL')
 def fuse(self,x,y,tag):
  self.rect(x-7,y-2,14,4,ink,.35,white,layer='SYMBOL')
  self.line(x-7,y,x+7,y,red,.35,layer='POWER')
  self.text(x,y-5.3,tag,3.5,ink,'c',True)
 def title(self,num,name,sub):
  self.code=num;self.name=name
  self.rect(9,9,402,279,ink,.6)
  self.line(9,31,411,31,ink,.45,layer='OUTLINE')
  self.rect(9,9,35,22,te,.45,pale)
  self.text(26.5,20,num,6.7,te,'c',True)
  self.text(51,20,name,6.8,ink,'l',True)
  self.text(403,20,sub,3.7,muted,'r')
  self.line(9,264,411,264,ink,.48,layer='OUTLINE')
  for x in [150,255,323,371]: self.line(x,264,x,288,ink,.32,layer='OUTLINE')
  for x,v,t in [(16,'项目名称','天塔之光的系统设计'),(157,'图名',name),(262,'控制器','S7-1200 / 1214C'),(330,'上位机','组态王 6.55'),(378,'图号 / 图幅',num+'   A3')]:
   self.text(x,270,v,3.1,muted);self.text(x,280,t,4.4 if x<255 else 3.7,ink,'l',True)
 def save(self):
  if self.d:
   zoom.extents(self.msp,factor=1.06)
   layout=self.d.layouts.get('Layout1')
   layout.page_setup(size=(420,297),margins=(5,5,5,5),units='mm')
   layout.add_viewport(center=(205,143.5),size=(410,287),view_center_point=(210,148.5),view_height=302,status=2)
   file=cad/(self.code+'_'+self.name+'.dxf')
   self.d.saveas(file);r=ezdxf.readfile(file);a=r.audit()
   assert not a.errors and not a.fixes,(file,a.errors,a.fixes)
   print(file.name,len(r.modelspace()),'entities, DXF audit OK')
  self.c.showPage()
 def section(self,x,y,v):
  self.line(x,y-3,x,y+3,te,.85,layer='OUTLINE');self.text(x+4,y,v,4.4,te,'l',True)
 def grid(self,x,y,widths,rows,h=10,fs=3.4,em=(),left=()):
  W=sum(widths);H0=h*len(rows)
  for i,row in enumerate(rows):
   if i==0 or i in em or i%2==0:self.rect(x,y+i*h,W,h,lw=0,fill=pale if i in em or i==0 else gray)
   tx=x
   for j,(w,v) in enumerate(zip(widths,row)):
    self.text(tx+2.2 if j in left else tx+w/2,y+i*h+h/2,v,fs,te if i==0 or i in em else ink,'l' if j in left else 'c',i==0 or i in em,w-3.5)
    tx+=w
  for i in range(1,len(widths)):self.line(x+sum(widths[:i]),y,x+sum(widths[:i]),y+H0,light,.19,layer='GUIDE')
  for i in range(1,len(rows)):self.line(x,y+i*h,x+W,y+i*h,light,.19,layer='GUIDE')
  self.rect(x,y,W,H0,muted,.27)

