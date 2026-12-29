from pathlib import Path
import csv,json
root=Path(__file__).resolve().parent.parent
tmp=root/'build'/'figures'
tmp.mkdir(exist_ok=True,parents=True)
out=root/'build'/'materials'
docs,cad,plc,hmi,qa=[out/n for n in ['01 设计报告','02 图纸与点表','03 博途程序','04 组态王','05 调试与答辩']]
for p in (docs,cad,plc,hmi,qa):p.mkdir(exist_ok=True,parents=True)
def put(p,s):p.write_text(s.strip()+'\n',encoding='utf-8-sig')
def table(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
# 独立人工读表
seq=[[12],[11],[10],[8],[1],[1,2,9],[1,5,8],[1,4,7],[1,3,6],[1],[2,3,4,5],[6,7,8,9],[1,2,6],[1,3,7],[1,4,8],[5,9],[1],[2,3,4,5],[6,7,8,9]]
assert len(seq)==19 and sum(map(len,seq))==46
masks=[sum(1<<(n-1) for n in g) for g in seq]
on=[[i+1 for i,g in enumerate(seq) if n in g] for n in range(1,13)]
q=['Q0.'+str(k) for k in range(8)]+['Q1.0','Q1.1','Q8.0','Q8.1']
loc=['中心','内环左上','内环右上','内环右下','内环左下','外环上','外环右','外环下','外环左','塔杆上','塔杆中','塔杆下']
pins=[f'A1 X12:{k}' for k in [2,3,4,5,6,8,9,10,11,12]]+['A2 X12:4','A2 X12:5']
com=['A1 1L']*5+['A1 2L']*5+['A2 1L']*2
io=[['符号','地址','端子','公共端','对象或位置'],['SB1','I0.0','A1 X10:7','A1 1M','启动，常开'],['SB2','I0.1','A1 X10:8','A1 1M','停止，常闭']]+[[f'HL{n+1}',q[n],pins[n],com[n],loc[n]] for n in range(12)]
kv=[['变量名','寄存器','数据类型','变量类型','方向','说明'],['StartReq','M100.0','BIT','I/O离散','写1','启动请求，PLC复位'],['StopReq','M101.0','BIT','I/O离散','写1','停止请求，PLC复位'],['Running','M102.0','BIT','I/O离散','只读','运行反馈'],['StopOK','M102.1','BIT','I/O离散','只读','常闭停止回路通断'],['BeatNo','M104','SHORT','I/O整数','只读','节拍号 MW104，0 为停止']]+[[f'HL{n+1}',q[n],'BIT','I/O离散','只读',loc[n]] for n in range(12)]
if __name__=='__main__':
 table(cad/'I_O分配.csv',io)
 table(cad/'动作时序.csv',[['灯号','输出']+list(range(1,20))]+[['HL'+str(i+1),q[i]]+[int(j+1 in on[i]) for j in range(19)] for i in range(12)])
 table(hmi/'数据词典_按寄存器录入.csv',kv)
 print(out)
