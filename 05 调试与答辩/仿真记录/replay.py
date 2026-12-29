"""重新解码 PLCSIM 存档，核对两次 M 读取间的 Q 数据和全部导出行。纯离线。"""
import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from check_trace import LAMPS, decode, evaluate, expected  # noqa: E402


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(folder):
    raw = rows(folder / 'wire.csv')
    points = rows(folder / 'samples.csv')
    reference = expected()
    changes, observed, different = [], Counter(), []
    last, accepted = -1, 0
    for k, r in enumerate(raw, 1):
        ctx = f'{folder.name} 第 {k} 次读取'
        require(int(r['seq']) == k, ctx + ' 流水号中断')
        t1, t, t2 = [float(r[z]) for z in ('begin_ms', 'q_read_ms', 'end_ms')]
        require(all(map(math.isfinite, (t1,t,t2))) and last <= t1 <= t <= t2, ctx+' 时标异常')
        last = t2
        a,i,q,b = [bytes.fromhex(r[z]) for z in ('M100_105_pre','I0','Q0_8','M100_105_post')]
        require(list(map(len, (a,i,q,b))) == [6,1,9,6], ctx+' 字节数异常')
        stable = a[2:] == b[2:]
        require(int(r['stable']) == stable, ctx + ' 状态一致性标记有误')
        if not stable:
            continue
        beat,run,permit = int.from_bytes(a[4:], 'big'), a[2]&1, a[2]>>1&1
        # HL1..8 use Q0. HL9..10 use Q1. HL11..12 use Q8.
        lamps = [q[byte]>>bit & 1 for byte, width in ((0,8),(1,2),(8,2)) for bit in range(width)]
        require(beat in range(20) and run == (beat != 0) and (permit or not run), ctx+' 反馈矛盾')
        require(tuple(n for n,v in zip(LAMPS,lamps) if v) == reference[beat], ctx+' 灯序有误')
        sb1, sb2 = i[0]&1,i[0]>>1&1
        if sb2 != permit:
            different.append(k)
        require(accepted < len(points), ctx + ' 缺少导出行')
        p = points[accepted]
        want = [beat,run,permit,*lamps,k,sb1,sb2,a[0]&1,a[1]&1]
        got = [int(p[name]) for name in ['BeatNo','Running','StopOK',*LAMPS,'seq','SB1','SB2','StartReq','StopReq']]
        require(float(p['time_ms']) == t and got == want, ctx+' 导出不一致')
        accepted += 1
        observed[beat] += 1
        if not changes or changes[-1][1] != beat:
            changes.append((t,beat))
    require(len(points) == accepted > 0, folder.name + ' 导出数量不符')
    print(f'{folder.name}  原始 {len(raw)}  稳定 {accepted}  过渡 {len(raw)-accepted}  '
          f'I0.1 与 StopOK 异步差异 {len(different)}')
    beat_path = [j for _,j in changes]
    log = (folder/'log.txt').read_text(encoding='utf8')
    events = [s.split() for s in log.splitlines() if s.startswith('REQUEST ')]
    require(re.search(rf'^TOTAL {len(raw)} consistent {accepted} transition {len(raw)-accepted} ', log, re.M),
            folder.name+' 采集日志计数不符')
    if folder.name in ('N01','N02'):
        off = folder.name == 'N01'
        require(beat_path == ([0] if off else [0,1,0,1,0]), '联锁测试拍号异常')
        require(all(int(p['StopOK']) == int(not off) for p in points),'停止许可异常')
        dual = ['StartReq','StopReq']
        requests = [['StartReq']] if off else [dual,['StartReq'],dual,['StartReq'],['StopReq']]
        require([e[2:] for e in events] == requests, '请求日志不全')
        for e,target in zip(events,[0] if off else [0,1,0,1,0]):
            segment = [p for p in points if 50 <= float(p['time_ms']) - float(e[1]) <= 180]
            require(segment and all(int(p['BeatNo']) == target and not int(p['StartReq'])
                        and not int(p['StopReq']) for p in segment),'请求清除或反馈异常')
        return
    status, results = evaluate(decode(folder/'samples.csv'))
    require(status == 0, ' '.join(results))
    require(set(observed) == set(range(20)), '未覆盖全部拍号')
    if folder.name.startswith('H'):
        require(not events and 'mode observe' in log, '联调记录必须只读采样')
    for line in results:
        print('  ' + line)


if __name__ == '__main__':
    for case in sorted(d for d in ROOT.iterdir() if d.is_dir() and (d/'wire.csv').exists()):
        check(case)
