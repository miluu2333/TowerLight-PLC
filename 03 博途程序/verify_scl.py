"""天塔之光 | 直接读入本目录的 FB_Tower.scl，逐扫描验证本工程用到的指令子集。
运行 python verify_scl.py（Python 3.9+，仅标准库）。没有外部设备读写。
不支持任意 SCL，不能代替博途编译、PLCSIM、组态通信和台架测试。
"""
from pathlib import Path
import ast, csv, hashlib, re, sys
if not __debug__: raise RuntimeError('请去掉 -O 优化选项后再运行')
folder=Path(__file__).resolve().parent
src=(folder/'FB_Tower.scl').read_bytes()
# 按教师原表独立逐列录入，元素是 HL 的物理编号。
reference=[(12,),(11,),(10,),(8,),(1,),(1,2,9),(1,5,8),(1,4,7),(1,3,6),(1,),
           (2,3,4,5),(6,7,8,9),(1,2,6),(1,3,7),(1,4,8),(5,9),(1,),(2,3,4,5),(6,7,8,9)]
outputs='Q0_0 Q0_1 Q0_2 Q0_3 Q0_4 Q0_5 Q0_6 Q0_7 Q1_0 Q1_1 Q8_0 Q8_1'.split()
def translate(data):
    # 只接受本程序的赋值、布尔表达式、比较、加法、IF、TON。
    full=data.decode('ascii')
    header,body=full.split('\nBEGIN',1)
    assert re.search(r'(?s)\bVAR\b[^:]*:.*?\bBeatTimer\s*:\s*TON_TIME\s*;',header.split('VAR_TEMP')[0])
    assert re.search(r'\bTick\s*:\s*Bool\s*;',header.split('VAR_TEMP')[0])
    assert body.count('#BeatTimer(')==1 and 'END_FUNCTION_BLOCK' in body
    s=body.split('END_FUNCTION_BLOCK',1)[0]
    lines=[]; pad=0; timers=0
    for ln in s.splitlines():
        x=ln.partition('//')[0].strip()
        if not x: continue
        x=re.sub(r'%([MIQ])(\d+)\.(\d+)',r'\1\2_\3',x).replace('%MW104','MW104')
        x=re.sub(r'#(?=[A-Za-z])','',x)
        for a,b in [('AND','and'),('OR','or'),('NOT','not'),('FALSE','False'),('TRUE','True')]:
            x=re.sub(r'\b'+a+r'\b',b,x)
        if x=='END_IF;':
            pad-=1; assert pad>=0; continue
        if x.startswith('IF ') and x.endswith(' THEN'):
            lines.append('    '*pad+'if '+x[3:-5].replace('=','==')+':')
            pad+=1; continue
        ton=re.fullmatch(r'BeatTimer\(IN := (.+), PT := T#(\d+)s, Q => (\w+)\);',x)
        if ton:
            timers+=1
            cond,seconds,dest=ton.groups()
            x=f'{dest} = delay({cond}, {int(seconds)*1000})'
        else:
            a,b=x.rstrip(';').split(' := ')
            assert re.fullmatch('[A-Za-z][A-Za-z_0-9]*',a)
            b=b.replace('=','==').replace('INT_TO_WORD(','(')
            x=f'{a} = {b}'
        lines.append('    '*pad+x)
    assert pad==0 and timers==1
    tree=ast.parse('\n'.join(lines))
    for n in ast.walk(tree):
        if not isinstance(n,(ast.Module,ast.Assign,ast.Name,ast.Constant,ast.BoolOp,ast.Or,ast.And,
                             ast.UnaryOp,ast.Not,ast.BinOp,ast.Add,ast.If,ast.Compare,ast.Eq,
                             ast.Gt,ast.Lt,ast.Call,ast.Store,ast.Load)):
            raise ValueError(ast.dump(n))
        if isinstance(n,ast.Call): assert isinstance(n.func,ast.Name) and n.func.id=='delay'
        if isinstance(n,ast.Name): assert not n.id.startswith('_')
    return compile(tree,'FB_Tower.scl (subset)','exec')
logic=translate(src)
class Unit:
    def __init__(self,dt=10):
        self.ms=-dt; self.dt=dt; self.origin=None
        self.m=dict(Armed=False,RunLamp=False,Beat=0,Tick=False,delay=self.ton,M100_0=False,M101_0=False)
    def ton(self,signal,pt):
        if not signal: self.origin=None
        elif self.origin is None: self.origin=self.ms
        return self.origin is not None and self.ms-self.origin>=pt
    def scan(self,start=False,ok=True,hstart=False,hstop=False):
        self.ms+=self.dt
        a=self.m
        a['I0_0']=start; a['I0_1']=ok
        if hstart:a['M100_0']=True
        if hstop:a['M101_0']=True
        for n in outputs+['M102_0','M102_1','MW104','ReqOn','ReqOff','StartKey','Permit']: a.pop(n,None)
        exec(logic,{'__builtins__':{}},a)
        beat=a['MW104']
        assert not a['M100_0'] and not a['M101_0']
        assert 0<=beat<=19 and (beat!=0)==a['M102_0'] and a['M102_1']==ok
        actual=tuple(i+1 for i,name in enumerate(outputs) if a[name])
        assert actual==(reference[beat-1] if beat else ()),(self.ms,beat,actual)
        return beat,actual
def main():
    report=[]
    def log(msg): print(msg); report.append(msg)
    log('FB_Tower.scl  SHA-256  '+hashlib.sha256(src).hexdigest())
    log('测试环境为 Python 标准库和毫秒时基的 TON 模型，实际读取源文件的执行部分。')
    rows=[['节拍','自启动起 ms','期望灯号','实际灯号','Q0.0 至 Q0.7','Q1.0 至 Q1.1','Q8.0 至 Q8.1','结果']]
    for dt,loops in [(10,100),(1,2),(7,2),(23,2)]:
        m=Unit(dt); assert m.scan()[0]==0
        first=m.ms+dt; last=0; count=0; times=[]
        while count<19*loops+1:
            b,lamps=m.scan(start=(last==0))
            assert b!=0 and m.ms-first<=(19*loops+1)*(1000+3*dt)
            if b!=last:
                assert b==last%19+1
                t=m.ms-first
                if count==0: assert t==0
                elif count==1: assert t==((1000+dt-1)//dt)*dt
                else: assert t-times[-1]==((1000+dt-1)//dt+2)*dt
                if dt==10 and count<19:
                    bits=''.join(str(int(m.m[v])) for v in outputs)
                    rows.append([b,t,' '.join(map(str,reference[b-1])),' '.join(map(str,lamps)),
                                 'b'+bits[:8],'b'+bits[8:10],'b'+bits[10:],'通过'])
                times.append(t); last=b; count+=1
        log(f'通过  扫描 {dt} ms，连续 {loops} 轮，第 19 拍回到第 1 拍。首轮用时 {times[19]} ms，常态拍间隔 {times[-1]-times[-2]} ms。')
    for step in range(1,20):
        for remote in (False,True):
            m=Unit();m.scan();b,_=m.scan(start=not remote,hstart=remote)
            for _ in range(2100):
                if b==step: break
                b,_=m.scan()
            assert b==step
            m.scan()
            assert m.scan(ok=remote,hstop=remote,start=True)==(0,())
            for k in range(5): assert m.scan(start=True)==(0,())
            assert m.scan()==(0,()) and m.scan(hstart=True)==(1,(12,))
    log('通过  19 拍各测常闭回路断开与远程停止，共 38 组。停止当扫描全灭，持续按启动不复起，释放重启回第 1 拍。')
    m=Unit()
    assert m.scan(start=True)==(0,()) and m.scan(start=True)==(0,())
    assert m.scan()==(0,()) and m.scan(hstart=True,hstop=True)==(0,())
    assert m.scan(ok=False)==(0,()) and m.scan(start=True,ok=False)==(0,())
    assert m.scan(start=True)==(0,()) and m.scan()==(0,()) and m.scan(start=True)==(1,(12,))
    for k in range(99): assert m.scan()[0]==1
    assert m.scan(hstop=True)==(0,())
    assert m.scan(hstart=True)==(1,(12,))
    m.m['Beat']=31;assert m.scan()==(1,(12,))
    m.m['Beat']=-2;assert m.scan()==(1,(12,))
    log('通过  上电按住启动、双命令同时到达、停止断线、定时到点同步停止、越界消除。')
    log('说明  时间是模型值，按固定周期调用 TON，包含一次关断和下一次启动的扫描延迟。硬件与博途验证另做。')
    if '--save' in sys.argv:
        path=folder.parent/'05 调试与答辩'
        path.mkdir(exist_ok=True)
        (path/'源码测试结果.txt').write_text('\n'.join(report)+'\n',encoding='utf-8-sig')
        with (path/'首轮输出实录_软件模型.csv').open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
if __name__=='__main__': main()

