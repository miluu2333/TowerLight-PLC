"""只读核对天塔之光的 CSV 采样记录。无 PLC 写入、无网络、无硬件接口。"""
from pathlib import Path
from statistics import median
import argparse
import csv
import io
import math
import re
import sys

LAMPS = [f'HL{n}' for n in range(1,13)]
TAGS = ['BeatNo','Running','StopOK'] + LAMPS
TIMING = Path(__file__).resolve().parent.parent / '02 图纸与点表' / '动作时序.csv'


def expected():
    with TIMING.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    if [row['灯号'] for row in rows] != LAMPS:
        raise ValueError('请检查动作时序表的灯号与行序')
    return [()] + [tuple(name for name, row in zip(LAMPS,rows) if int(row[str(i)])) for i in range(1,20)]


def decode(path):
    data = path.read_bytes()
    if data.startswith((b'\xff\xfe',b'\xfe\xff')):
        return data.decode('utf-16')
    for enc in ('utf-8-sig','gb18030'):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            pass
    raise ValueError('请将工作副本另存为 UTF-8 CSV')


def number(value, bit=False):
    v = value.strip().upper()
    if bit and v in ('TRUE','FALSE','真','假'):
        n = int(v in ('TRUE','真'))
    elif re.fullmatch(r'(?:W#|WORD#)?16#[0-9A-F_]+',v):
        n = int(v.split('#')[-1].replace('_',''), 16)
    elif re.fullmatch(r'[0-9]+(?:[,.]0+)?',v):
        n = int(re.split('[,.]',v)[0])
    else:
        raise ValueError('出现空值、未知状态或无效数据')
    if bit and n not in (0,1):
        raise ValueError('布尔量只接受 0 或 1')
    return n


def header(cells):
    cols, unit = {}, None
    for i, name in enumerate(cells):
        key = name.replace('"','').strip()
        matches = [tag for tag in TAGS if re.search(r'(?<![a-z0-9_])'+tag+r'(?![a-z0-9_])', key, re.I)]
        simple = re.sub(r'[\s_()\[\]/]','',key).casefold()
        if simple in ('timems','tms','时间ms','时间毫秒','相对时间ms','zeitms'):
            matches, unit = ['time'], 1.0
        elif simple in ('times','ts','时间s','时间秒','相对时间s','zeits'):
            matches, unit = ['time'], 1000.0
        if len(matches)>1 or (matches and matches[0] in cols):
            return None
        if matches:
            cols[matches[0]] = i
    if set(cols) == set(TAGS + ['time']):
        return cols,unit


def samples(text):
    for delimiter in (';',',','\t'):
        rows = csv.reader(io.StringIO(text),delimiter=delimiter)
        for cells in rows:
            if rows.line_num>100:
                break
            info = header(cells)
            if not info:
                continue
            columns,unit = info
            for row in rows:
                if not any(v.strip() for v in row):
                    continue
                if len(row) != len(cells):
                    raise ValueError(f'第 {rows.line_num} 行列数与表头不同，检查分隔符和小数点')
                try:
                    ms = float(row[columns['time']].strip().replace(',','.'))*unit
                    if not math.isfinite(ms):
                        raise ValueError('时间无效')
                    values = {key:number(row[columns[key]],key!='BeatNo') for key in TAGS}
                except (ValueError,IndexError) as exc:
                    raise ValueError(f'第 {rows.line_num} 行格式错误，检查空项、时间及状态值') from exc
                yield rows.line_num,ms,values
            return
    raise ValueError('找不到完整的 16 列。请按上机说明规范时间单位及信号名，保留原始导出文件。')


def evaluate(text):
    truth = expected()
    previous = previous_ms = step_start = cycle_start = None
    periods, intervals = [], []
    starts = stops = wraps = count = 0
    observed_start = complete_cycle = False
    start_gap = 0.0
    first_timing_error = None
    max_gap = 0.0
    for line, ms, data in samples(text):
        count += 1
        b = data['BeatNo']
        actual = tuple(tag for tag in LAMPS if data[tag])
        def require(ok, reason):
            if not ok:
                raise ValueError(f'第 {line} 行，{ms:g} ms，{reason}')
        require(0<=b<=19,'拍号超出 0～19')
        require(actual==truth[b],f'第 {b} 拍应为 {" ".join(truth[b]) or "全灭"}，记录为 {" ".join(actual) or "全灭"}')
        require(data['Running']==int(b>0),'Running 与拍号不一致')
        require(data['StopOK'] or b==0,'停止回路反馈已断开，仍在运行')
        if previous_ms is not None:
            require(ms>previous_ms,'时间必须严格递增')
            max_gap = max(max_gap,ms-previous_ms)
        if previous is not None and b!=previous:
            require(b==0 or b==previous%19+1, f'拍号从 {previous} 跳到 {b}，检查漏采或跳拍')
            if b==0:
                stops+=1
                cycle_start=step_start=None
                observed_start=False
            else:
                if previous==0:
                    starts+=1
                    observed_start=True
                elif step_start is not None:
                    elapsed=ms-step_start
                    intervals.append(elapsed)
                    # Each edge occurred between its last two samples. Gaps
                    # elsewhere in the file cannot explain this interval.
                    low=1000-start_gap
                    high=1100+(ms-previous_ms)
                    if first_timing_error is None and not low-1e-6<=elapsed<=high+1e-6:
                        first_timing_error=(line,previous,elapsed,low,high)
                step_start=ms
                start_gap=ms-previous_ms
                if b==1:
                    if previous==19:
                        wraps+=1
                        if cycle_start is not None:
                            periods.append(ms-cycle_start)
                            if observed_start:
                                complete_cycle=True
                    cycle_start=ms
        previous,previous_ms=b,ms
    if not count:
        raise ValueError('没有采样数据')
    lines=[f'样本 {count} 条，最大间隔 {max_gap:g} ms，启动 {starts} 次，回卷 {wraps} 次，停止 {stops} 次。']
    if periods:
        lines.append('从第 1 拍到下一轮第 1 拍的实录间隔为 '+', '.join(f'{n:g}' for n in periods)+' ms。')
    if intervals:
        lines.append(f'完整拍间隔最短 {min(intervals):g} ms，中位 {median(intervals):g} ms，最长 {max(intervals):g} ms。')
    if not complete_cycle or previous!=0:
        lines.append('证据不足。请在同一次运行中记录停机、启动、连续 19 拍、回到第 1 拍和再次停机，并以停机结束。')
        return 2, lines
    if max_gap>250:
        lines.append('采样间隔较大，需复核。建议把最大间隔降至 250 ms 以内，防止漏掉短暂输出。')
        return 2, lines
    if first_timing_error is not None:
        line,beat,elapsed,low,high=first_timing_error
        lines.append(f'第 {line} 行前的第 {beat} 拍间隔为 {elapsed:g} ms，超出参考范围 {low:g}～{high:g} ms。请核对 PT、记录时基与扫描周期。')
        return 2, lines
    lines.append('记录内的灯序、运行反馈、停止许可和回卷符合点表。只核对已采样的信号，实灯需另行观察。')
    return 0, lines


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',type=Path,help='测量结果 CSV 工作副本')
    ns=parser.parse_args()
    try:
        status,lines=evaluate(decode(ns.csv))
    except (ValueError,OSError,csv.Error) as err:
        print('未通过。',err,file=sys.stderr)
        return 1
    print('\n'.join(lines))
    return status


if __name__=='__main__':
    sys.exit(main())

