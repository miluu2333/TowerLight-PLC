from draft import *
c=canvas.Canvas(str(cad/'电气接线与控制流程_A3.pdf'),pagesize=(420*mm,297*mm),pageCompression=1)
c.setTitle('天塔之光 | 电气接线与控制流程');c.setAuthor('miluu2333')
def start(n,t,sub):
 global p,T,L,B,A,P,D,C
 p=Page(c);p.title(n,t,sub);T=p.text;L=p.line;B=p.rect;A=p.arrow;P=p.path;D=p.dot;C=p.circ
def contact(x,y,nc=False):
 L(x-7,y,x-5,y,ink);L(x+5,y,x+7,y,ink)
 L(x-5,y,x+5,y if nc else y-4.5,ink,.53,layer='SYMBOL')
 C(x-5,y,.72,ink,.25,white);C(x+5,y,.72,ink,.25,white)
def earth(x,y):
 L(x,y,x,y+4,te,.4);L(x-4,y+4,x+4,y+4,te,.4);L(x-2.7,y+5.7,x+2.7,y+5.7,te,.4);L(x-1.2,y+7.4,x+1.2,y+7.4,te,.4)
def equip(x,y,w,h,text1,text2):
 B(x,y,w,h,ink,.4,gray);T(x+w/2,y+h*.34,text1,4.1,ink,'c',True,w-5);T(x+w/2,y+h*.69,text2,3.23,muted,'c',False,w-5)
start('E01','供电、输入与通信接线图','控制电源 DC 24 V     /     CPU 1214C AC/DC/RLY     /     SM 1223')
p.section(18,42,'01   实验台预接区与控制电源')
B(17,51,238,68,muted,.27,None,True)
T(23,58,'交流侧由实验室预接，维持原保护与接地。',3.55,muted)
equip(24,68,51,38,'实验台电源','总开关与支路保护')
for y,tag,pin in [(74,'L1','X10:1   L1'),(87,'N','X10:2   N'),(100,'接地排','X10:3   FE')]:
 L(75,y,146,y,te if y==100 else ink,.4);p.terminal(75,y);p.terminal(146,y);T(84,y-4,tag,3.45);T(152,y,pin,3.55)
B(146,65,100,44,ink,.4);L(186,65,186,109,light,.23)
T(216,77,'A1   CPU 1214C',4,te,'c',True)
T(216,87,'AC/DC/RLY',3.55,ink,'c');T(216,97,'X10:4、5 不并接外电源',3.12,muted,'c')
D(105,100,te);L(105,100,105,104,te);earth(105,104)
T(23,113,'AC 120–240 V',3.1,muted)
p.section(18,130,'02   DC 24 V 控制回路与开关量输入')
B(182,142,69,67,ink,.4)
T(216.5,149,'A1   数字输入',4,te,'c',True)
for y,t in [(161,'X10:7    I0.0     启动'),(181,'X10:8    I0.1     停止'),(201,'X10:6    1M       输入公共端')]:T(188,y,t,3.65)
T(21,149,'PS1   实验台直流电源',3.65,ink,'l',True)
L(24,161,99,161,red,.43,layer='POWER');p.fuse(60,161,'FU1')
L(85,161,85,181,red,.4);D(85,161,red)
L(85,181,99,181,red,.4)
for y,nc,st,ref in [(161,False,'SB1   启动 / 常开','101'),(181,True,'SB2   停止 / 常闭','102')]:
 contact(106,y,nc);L(113,y,182,y);T(122,y-4,st,3.5);T(166,y-3.3,ref,3.0,muted)
 L(106,y-(0 if nc else 2.3),106,y-7,ink,.24,True,layer='SYMBOL');L(102,y-7,110,y-7,ink,.5)
 p.terminal(182,y)
L(24,201,182,201,wire,.4)
for y,t in [(161,'L+'),(201,'M')]:p.terminal(24,y);T(24,y-5,t,3.7,red if y==161 else wire,'c',True);p.terminal(182,y)
B(182,218,69,37,ink,.4);T(216,225,'A2   SM 1223',3.9,te,'c',True)
for y,tag,pin in [(235,'PS1   L+','X10:1    L+'),(248,'PS1   M','X10:2    M')]:
 L(24,y,182,y,red if y==235 else wire,.38);p.terminal(24,y);p.terminal(182,y);T(24,y-5,tag,3.6,ink,'l',True);T(187,y,pin,3.5)
p.fuse(72,235,'FU2');T(142,231,'201',3.1,muted);T(221,242,'X11:1   FE',3.3)
p.terminal(251,242);L(251,242,258,242,te,.38);earth(258,242)
T(25,213,'独立供电的扩展模块与灯组共用 PS1 的 0 V 参考。',3.45,muted)
L(265,37,265,257,light,.28,layer='GUIDE')
p.section(274,42,'03   设备布局与信号路径')
equip(278,54,121,24,'上位机   KingView 6.55','S71200Tcp  61.6.14.30     /     以太网')
L(338.5,78,338.5,102,te,.5,True,'SIGNAL');T(344,90,'PROFINET 接口',3.3,te)
equip(278,102,121,25,'A1   CPU 1214C','6ES7 214-1BG40-0XB0')
L(338.5,127,338.5,144,te,.46,True,'SIGNAL');T(344,135,'背板总线',3.3,te)
equip(278,144,121,25,'A2   SM 1223   DI 8 / DQ 8','6ES7 223-1PH32-0XB0')
p.section(274,185,'04   接线说明')
for i,s in enumerate(['1   同名 L+、M 引用 PS1，灯组另见 E02。','2   停止回路正常时 I0.1 为 1，断开时为 0。','3   FE 接实验台接地排，保护接地保持原接法。','4   FU1、FU2 按负载和导线允许电流选用。','5   虚线表示通信、机械联动或预接区边界。','6   仅在断电并经教师核准后核对端子。']):
 T(275,198+i*10,s,3.52,ink if i!=5 else red)
p.save()
start('E02','继电器输出与灯组接线图','12 路 DC 24 V 指示灯     /     继电器触点按失电状态绘制')
p.section(18,42,'01   支路保护');p.section(103,42,'02   PLC 公共端与内部常开触点');p.section(250,42,'03   外接端子、灯具及回流')
L(25,58,25,210,red,.52,layer='POWER');L(389,70,389,231,wire,.52)
T(25,52,'PS1  L+',3.7,red,'c',True);T(389,52,'PS1  M',3.7,wire,'c',True)
for k,(baseY,rows,tag,pin,dev) in enumerate([(58,list(range(5)),'1L','X12:1','A1'),(134,list(range(5,10)),'2L','X12:7','A1'),(210,[10,11],'1L','X12:3','A2')]):
 y0=baseY;last=y0+12*len(rows)
 B(100,y0-6,127,12*len(rows)+12,ink,.34)
 L(25,y0,100,y0,red,.44,layer='POWER');p.fuse(56,y0,'FU'+str(k+3));D(25,y0,red)
 T(79,y0-3.6,str(301+k),3.15,muted);p.terminal(100,y0)
 L(100,y0,122,y0,red,.36);L(122,y0,122,last,red,.42);T(129,y0,dev+'   '+pin+'     '+tag,3.8,te,'l',True)
 T(221,y0,('CPU 1214C' if k<2 else 'SM 1223'),3.45,muted,'r')
 for i,n in enumerate(rows):
  y=y0+12*(i+1);L(122,y,140,y,red,.36);D(122,y,red);contact(147,y);L(154,y,227,y)
  T(165,y-3.4,q[n],3.65,ink,'l',True);T(219,y-3.4,pins[n].split()[1],3.25,muted,'r')
  L(227,y,314,y);L(314,y,389,y);p.terminal(227,y);p.terminal(266,y,1.52)
  T(245,y-3.3,str(401+n),3.2,muted,'c');T(266,y-4.1,'XT1:'+str(n+1),3.05,muted,'c')
  p.lamp(314,y,4.15);T(304,y-3.3,'HL'+str(n+1),3.62,ink,'r',True);T(328,y-3.3,loc[n],3.48)
  D(389,y);p.terminal(366,y,1.18)
 if k==2:
  T(241,y0,'A2 的 a.0、a.1 取 Q8.0、Q8.1，地址以设备组态为准。',3.4,te)
L(389,231,389,234,wire,.52)
T(19,248,'同名电源见 E01。FU3～FU5 分别保护三个公共端。灯具采用内置限流的 DC 24 V 指示灯，正端接继电器输出，负端经端子排返回 M。',3.42)
T(19,257,'XT1 为设计端子编号，右侧空心圆表示回流端子。扩展模块其余触点预留。严禁将 CPU 交流供电接入灯组回路。',3.42,red)
p.save()
start('E03','外部信号分布与灯光时序表','12 个灯位     /     19 个节拍     /     实心标记表示该输出接通')
p.section(18,42,'01   天塔灯位与按钮布置')
cx,cy=88,102
C(cx,cy,45,wire,.43);C(cx,cy,23,wire,.43);L(cx,cy,cx,205,muted,.3,True)
pos=[(0,0),(-16.26,-16.26),(16.26,-16.26),(16.26,16.26),(-16.26,16.26),(0,-45),(45,0),(0,45),(-45,0),(0,60),(0,75),(0,90)]
for i,(dx,dy) in enumerate(pos):
 x,y=cx+dx,cy+dy
 C(x,y,5.1,te,.43,pale);T(x,y,str(i+1),4,te,'c',True)
 if i>=9:
  L(x+6,y,x+17,y,muted,.23);T(x+19,y,q[i],3.35,muted)
B(84,199,8,6);B(79,205,18,5);P([(69,213),(79,210),(97,210),(107,213),(101,219),(75,219)],ink,.4,close=True,fill=gray)
P([(75,219),(66,241),(110,241),(101,219)],ink,.45);L(58,241,118,241,ink,.55)
for x,col,tx in [(29,te,'SB1   启动'),(103,red,'SB2   停止')]:C(x,253,3.75,col,.45,white);T(x+8,253,tx,3.5,col,'l',True)
L(149,38,149,258,light,.29)
p.section(159,42,'02   规定时序与输出地址')
rows=[['灯','地址','位置']+list(range(1,20))]+[[f'HL{i+1}',q[i],loc[i]]+['']*19 for i in range(12)]
p.grid(158,53,[16,18,20]+[10]*19,rows,10.4,3.38)
for j,g in enumerate(seq):
 for n in g:
  x,y=217+j*10,53+(n+.5)*10.4;C(x,y,1.5,te,.34,te)
  L(x-.94,y,x+.94,y,te,.35);L(x,y-.94,x,y+.94,te,.35)
p.section(159,201,'03   节拍分段及校验点')
p.grid(158,211,[32,111,101],[['拍号','可观察现象','检查方法'],['01–04','塔杆由下向上，接入外环下方','HL12 → HL11 → HL10 → HL8'],['05–10','从中心展开，末拍回到中心','第 6 拍为 HL1、HL2、HL9'],['11–16','整环交替，再按径向分组','第 16 拍为 HL5、HL9，中心熄灭'],['17–19','中心、内环、外环，随后回卷','第 19 拍后直接接第 1 拍']],9.2,3.42,left=(1,2))
p.save()

start('F01','程序控制流程与工艺顺序图','启动立即显示第 1 拍     /     停止优先     /     定时到达后推进一拍')
p.section(18,42,'01   OB1 每次调用 FB_Tower 的处理流程')
def box(x,y,w,h,t,em=False):
 B(x-w/2,y-h/2,w,h,te if em else ink,.38,pale if em else white);T(x,y,t,3.53,te if em else ink,'c',em,w-4)
def dia(x,y,w,h,t):
 P([(x-w/2,y),(x,y-h/2),(x+w/2,y),(x,y+h/2)],wire,.36,close=True,fill=gray);T(x,y,t,3.45,ink,'c',False,w*.68)
def down(x,y,yy,tx=''):
 A([(x,y),(x,yy)])
 if tx:T(x+4,(y+yy)/2,tx,3.1,te)
box(89,59,115,13,'读启动与停止命令，复位已采样的请求',True)
down(89,65.5,75)
box(89,82,115,14,'计算许可与运行自保持，再更新 Armed')
down(89,89,98)
box(89,105,115,14,'调用 TON，输入为 RunLamp 且上一扫描未到时')
down(89,112,121)
dia(89,132,76,22,'运行有效？')
A([(127,132),(155,132)]);T(140,128,'否',3.3,red);box(185,132,60,14,'Beat 置 0，全灯灭')
down(89,143,153,'是')
box(89,160,102,14,'若 Beat 小于 1 或大于 19，置为 1')
down(89,167,177)
dia(89,188,76,22,'本次 Tick 有效？')
A([(127,188),(155,188)]);T(140,184,'是',3.3,te);box(185,188,60,14,'Beat 加 1，超过 19 回 1')
down(89,199,215,'否')
A([(185,195),(185,222),(140,222)])
box(89,222,102,14,'按拍号译码并写入十二路输出',True)
down(89,229,240)
box(89,247,115,14,'刷新 M102.0、M102.1 和 MW104，返回主程序')
A([(215,132),(224,132),(224,247),(146.5,247)])
A([(31.5,247),(22,247),(22,59),(31.5,59)],muted,.34,True)
T(25,236,'下一扫描',3.05,muted)
L(231,38,231,257,light,.28)
p.section(241,42,'02   工艺顺序与状态转换')
box(280,59,72,13,'S0   停止 / 等待启动',True)
A([(316,59),(368,59),(368,74)]);T(343,54,'许可且新启动',3.22,te,'c')
box(368,81,66,14,'S1   HL12')
A([(335,81),(320,81)]);box(283,81,74,14,'S2 至 S19   见下表')
A([(283,88),(283,98),(368,98),(368,88)]);T(325.5,102,'第 19 拍到时回第 1 拍',3.13,te,'c')
A([(246,81),(240,81),(240,59),(244,59)],red,.36,True)
T(320,112,'任一运行拍收到停止命令，优先转至 S0。',3.42,red,'c')
rows=[['状态','接通灯号','到时转向','状态','接通灯号','到时转向']]
for i in range(10):
 row=[]
 for j in [i,i+10]:
  row+=([f'S{j+1}',', '.join(map(str,seq[j])),f'S{(j+1)%19+1}'] if j<19 else ['S0','全灭','等待启动'])
 rows.append(row)
p.grid(240,121,[18,38,25]*2,rows,9.6,3.35)
T(241,236,'状态 S1～S19 分别对应 Beat 的同名拍号。',3.43)
T(241,245,'定时预置 1 s，扫描和复位会使实际间隔略长。',3.43)
T(241,254,'上电或停机后须先释放启动，再重新按下。',3.43)
p.save()
c.save()

