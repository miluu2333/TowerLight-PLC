from draft import *
c=canvas.Canvas(str(plc/'完整梯形图_23个网络.pdf'),pagesize=(210*mm,297*mm),pageCompression=1)
c.setTitle('天塔之光 | 主程序调用与 FB_Tower 梯形图');c.setAuthor('miluu2333')
p=Page(c,210,297,False)
L,T,B,P=p.line,p.text,p.rect,p.path
x0,x1=26,184
def title(page,t,r):
 T(14,13,'电气控制与PLC课程设计     /     天塔之光的系统设计',3.25,muted)
 T(196,13,'S7-1200    ·    LAD    /    '+r,3.25,te,'r',True)
 L(14,19,196,19,te,.46)
 T(14,29,t,6.4,ink,'l',True)
 L(14,280,196,280,light,.24)
 T(14,287,'TowerLight-PLC    /    S7-1200',3.1,muted)
 T(196,287,f'梯形图    L{page:02d}    /    05',3.1,te,'r',True)
def caption(y,title,sub=''):
 B(14,y-4.4,182,8.8,lw=0,fill=gray)
 T(17,y,title,3.65,te,'l',True)
 if sub:T(193,y,sub,3.07,muted,'r',False,95)
def rails(a,b):
 for x in [x0,x1]:L(x,a,x,b,ink,.65)
def simple(y,cs,out,r=False,start=x0):
 prev=start
 for x,t,*nc in cs:
  L(prev,y,x-1.8,y);contact(x,y,t,bool(nc));prev=x+1.8
 L(prev,y,160,y);coil(164,y,out,r);L(168,y,x1,y)
def contact(x,y,name,nc=False):
 for dx in (-1.8,1.8):L(x+dx,y-3.1,x+dx,y+3.1,ink,.47)
 if nc:L(x-3.2,y+3.9,x+3.2,y-3.9,ink,.39)
 T(x,y-6.6,name,3.6,ink,'c',True)
def coil(x,y,name,rs=False):
 for s in (-1,1):P([(x+s*(4-1.9*(i/12)**2),y+i/3) for i in range(-12,13)],ink,.48)
 T(x,y-7,name,3.65,te,'c',True)
 if rs:T(x,y,'R',3.55,ink,'c',True)
def op(x,y,w,text):
 B(x-w/2,y-3.9,w,7.8,ink,.34,white);T(x,y,text,3.3,ink,'c',True,w-3)
def formula(y,tag,rc=''):
 T(17,y,tag,3.25,muted,'c')
 if rc:T(95,y+5.5,rc,2.9,muted,'c')
def move(y,fun,x=135):
 L(x+24,y,x1,y);op(x,y,48,fun)
def note(y,txt):
 T(17,y,txt,3.28,muted,'l',False,176)
title(1,'主程序调用与启停保持','OB1  ·  N01–N05')
caption(43,'OB1    主循环调用','每个扫描周期仅执行一次，EN 无条件接通')
rails(51,68);L(x0,60,76,60);L(134,60,x1,60);B(76,54,58,12,ink,.33,white)
T(105,50.7,'"DB_Tower"',3.0,te,'c',True);T(105,60,'"FB_Tower"',3.7,ink,'c',True)
T(79,60,'EN',2.55,muted);T(131,60,'ENO',2.55,muted,'r')
caption(76,'N01    采样与应答','先复制两条请求，再分别复位已读取的命令位')
rails(84,147)
for i,(source,dest) in enumerate([('%M100.0','#ReqOn'),('%M101.0','#ReqOff'),('#ReqOn','%M100.0'),('#ReqOff','%M101.0')]):
 y=94+i*15.5;formula(y,'abcd'[i]);simple(y,[(63,source)],dest,i>=2)
caption(155,'N02–N03    启动请求与停止许可','常闭按钮正常时有电，I0.1 在程序内用常开触点')
rails(162,210);formula(173,'02');simple(173,[(77,'%I0.0')],'#StartKey')
P([(48,173),(48,187),(75.2,187)]);contact(77,187,'#ReqOn');P([(78.8,187),(110,187),(110,173)])
formula(204,'03');simple(204,[(60,'%I0.1'),(102,'#ReqOff',1)],'#Permit')
caption(219,'N04–N05    运行自保持与重新允许启动','先使用上次的 Armed，再记录本次松键状态')
rails(226,275);formula(237,'04');simple(237,[(46,'#Permit'),(99,'#RunLamp')],'#RunLamp')
P([(63,237),(63,252),(80.2,252)]);contact(82,252,'#Armed');L(83.8,252,114.2,252);contact(116,252,'#StartKey');P([(117.8,252),(139,252),(139,237)])
formula(269,'05');simple(269,[(62,'#StartKey',1)],'#Armed')
c.showPage()
title(2,'定时、步进与循环','N06–N10')
caption(43,'N06    单次到时信号','BeatTimer 是静态 IEC_TIMER，多重实例保存在背景 DB')
rails(52,85);L(x0,68,44.2,68);contact(46,68,'#RunLamp');L(47.8,68,79.2,68);contact(81,68,'#Tick',1);L(82.8,68,104,68)
B(104,58,37,24,ink,.4,white);T(122.5,54.4,'#BeatTimer',3.4,te,'c',True);T(122.5,62,'TON',3.7,ink,'c',True)
T(107,68,'IN',3.1);T(107,77,'PT',3.1);T(138,68,'Q',3.1,ink,'r');T(138,77,'ET',3.1,muted,'r');T(99,77,'T#1s',3.4,te,'r',True);L(100,77,104,77)
L(141,68,160,68);coil(164,68,'#Tick');L(168,68,x1,68)
note(91,'Tick 是 Q 的独立副本。到时后下一扫描 IN 为 0，定时器复位，再下一扫描重新计时。')
caption(103,'N07–N10    拍号处理','以下四个网络从上到下执行，先更新拍号，后译码')
rails(111,196)
formula(122,'07');L(x0,122,54.2,122);contact(56,122,'#RunLamp',1);L(57.8,122,111,122);move(122,'MOVE    0  →  #Beat')
formula(142,'08');L(x0,142,42.2,142);contact(44,142,'#RunLamp');L(45.8,142,65,142);op(80,142,30,'#Beat  <  1');L(95,142,111,142);move(142,'MOVE    1  →  #Beat')
P([(59,142),(59,155),(65,155)]);op(80,155,30,'#Beat  >  19');P([(95,155),(102,155),(102,142)])
formula(175,'09');L(x0,175,51.2,175);contact(53,175,'#Tick');L(54.8,175,100,175);op(131,175,62,'ADD    #Beat  +  1  →  #Beat');L(162,175,x1,175)
formula(191,'10');L(x0,191,48,191);op(64,191,32,'#Beat  >  19');L(80,191,111,191);move(191,'MOVE    1  →  #Beat')
caption(207,'FB_Tower    局部变量','静态量不保持，初值为 0 或 FALSE')
p.grid(17,217,[33,38,105],[['存储区','类型','名称或用途'],['Static','Bool','Armed、RunLamp、Tick'],['Static','Int','Beat，取值 0～19'],['Static','IEC_TIMER','BeatTimer，TON 延时实例'],['Temp','Bool','ReqOn、ReqOff、StartKey、Permit']],9.2,3.45,left=(2,))
note(271,'比较器选 Int。N08 两个比较器并联。N10 在本次扫描内完成回卷，灯组不会收到第 20 拍。')
c.showPage()
def lampnet(i,y,pitch=11):
 n=i-1;beats=on[n]
 caption(y,f'N{10+i}    HL{i}   {loc[n]}',q[n]+'    /    '+pins[n]+'    /    '+com[n])
 ty=y+16
 by=ty+(len(beats)-1)*pitch
 rails(ty-8.6,by+5.4)
 L(x0,ty,47.2,ty);contact(49,ty,'#RunLamp');L(50.8,ty,71,ty)
 L(71,ty,71,by);L(133,ty,133,by)
 for j,v in enumerate(beats):
  yy=ty+j*pitch;L(71,yy,85,yy);op(102,yy,34,'#Beat  ==  '+str(v));L(119,yy,133,yy)
 L(133,ty,160,ty);coil(164,ty,'%'+q[n]);L(168,ty,x1,ty)
 return by
title(3,'灯组译码  /  中心与内环上部','N11–N13')
lampnet(1,43,10);lampnet(2,163,10);lampnet(3,223,10)
c.showPage()
title(4,'灯组译码  /  内环下部与外环','N14–N17')
for i in range(4):lampnet(4+i,43+i*59,10.2)
c.showPage()
title(5,'灯组译码与监控反馈','N18–N23')
lampnet(8,43,9.6);lampnet(9,110,9.6)
lampnet(10,168);lampnet(11,196);lampnet(12,224)
caption(251,'N23    反馈至上位机','三个并列支路无条件刷新，MW104 使用 16 位位型')
# 三路在同一网络内按并列独立梯级处理
rails(258,278)
for left,right,x,y in [('#RunLamp','%M102.0',0,264),('%I0.1','%M102.1',0,274)]:
 L(x0,y,38.8,y);L(42.4,y,77,y);L(85,y,96,y)
 for dx in (-1.8,1.8):L(40.6+dx,y-2.3,40.6+dx,y+2.3,ink,.4)
 T(40.6,y-4.2,left,2.7,ink,'c',True)
 for s in (-1,1):P([(81+s*(4-1.8*(i/10)**2),y+i*.23) for i in range(-10,11)],ink,.42)
 T(81,y-4.2,right,2.8,te,'c',True)
L(96,259,96,278,ink,.6);L(102,259,102,278,ink,.6);L(102,269,111,269);op(143,269,64,'MOVE    #Beat  →  %MW104');L(175,269,x1,269)
c.showPage();c.save()
