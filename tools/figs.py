from draft import *
def model(name,height):
 global c,p,L,T,B,A
 c=canvas.Canvas(str(tmp/(name+'.pdf')),pagesize=(160*mm,height*mm))
 p=Page(c,160,height,False);L,T,B,A=p.line,p.text,p.rect,p.arrow
def block(x,y,w,h,s,t):
 B(x,y,w,h,wire,.31,gray)
 T(x+w/2,y+h*.32,s,3.9,ink,'c',True,w-3)
 T(x+w/2,y+h*.72,t,3.08,muted,'c',False,w-3)
model('system',61)
block(1,38,36,21,'现场按钮','SB1 启动   SB2 停止')
block(54,38,52,21,'S7-1200 控制器','CPU 1214C 和 SM 1223')
block(123,38,36,21,'天塔灯组','HL1～HL12')
block(51,1,58,18,'组态王监控','发送请求，读取状态和 Q 映像')
A([(37,48),(54,48)]);A([(106,48),(123,48)])
T(45,42,'2 DI',3.2,te,'c',True);T(114.5,42,'12 DQ',3.2,te,'c',True)
A([(69,19),(69,38)],te);T(65,29,'启动、停止请求',3.22,te,'r')
A([(91,38),(91,19)],wire);T(95,29,'运行、拍号与灯态',3.22,wire)
c.showPage();c.save()
model('scan',60)
T(2,5,'到点前后四次扫描的信号变化',3.6,te,'l',True);T(158,5,'以第 15 拍切换至第 16 拍为例',2.9,muted,'r')
xs=[43,72,101,130,158]
for i,t in enumerate(['到点前','到点','复位','重新计时']):
 T(xs[i]+14,14,t,3.25,ink,'c',True);L(xs[i],10,xs[i],58,light,.18,True)
L(158,10,158,58,light,.18,True)
for i,(title,vs) in enumerate([('TON 输入 IN',[1,1,0,1]),('Tick（调用后）',[0,1,0,0]),('中心灯 HL1',[1,0,0,0])]):
 y=24+10*i;T(2,y,title,3.32,ink)
 path=[]
 for j,val in enumerate(vs):
  yc=y+(2.85 if val==0 else -2.85)
  path+=[(xs[j],yc),(xs[j+1],yc)]
 p.path(path,te if i==1 else wire,.49)
 T(40,y-2.7,'1',2.4,muted,'r');T(40,y+2.7,'0',2.4,muted,'r')
T(2,54,'执行后的 Beat',3.3)
for i,b in enumerate([15,16,16,16]):
 B(xs[i]+.4,50.5,xs[i+1]-xs[i]-.8,7,lw=0,fill=pale if i else gray)
 T(xs[i]+14,54,str(b),3.35,te if i else ink,'c',True)
c.showPage();c.save()
