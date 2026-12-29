"""Check the engineering tables and the source model using the standard library."""
from collections import Counter
from pathlib import Path
import csv
import struct
import subprocess
import sys
from tia_sources import check as check_tia
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / '02 图纸与点表'
PLC = ROOT / '03 博途程序'
KV = ROOT / '04 组态王'
QA = ROOT / '05 调试与答辩'


def table(file):
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def require(value, reason):
    if not value:
        raise ValueError(reason)


def check_project(symbols):
    """Check the distributed archive and its saved compile transcript without opening a PLC."""
    name = 'TowerLight_V13'
    with ZipFile(PLC / (name + '.zap13')) as project:
        require(project.testzip() is None, 'Archive CRC error')
        paths = project.namelist()
        require(len(paths) == len(set(paths)), 'Duplicate project entries')
        require([p for p in paths if p.endswith('.ap13')] == [name + '.ap13'], 'V13 project entry')
        require(not any(p.startswith(('Logs/', 'UserFiles/', 'TMP/')) and not p.endswith('/')
                        for p in paths), 'Exclude workstation logs and local attachments')
        desc = ET.fromstring(project.read(name + '.ap13'))
        require(desc.get('Type') == 'Project' and desc.get('ProjectCompatibilityVersion') == '13.0.1.0',
                'Expected TIA V13 SP1')
        require(project.getinfo('System/PEData.idx').file_size > 0, 'Missing project index')
        # Quick presence checks do not decode the Siemens database or prove execution.
        data = project.read('System/PEData.plf')
        for marker in ['PLC_1', 'FB_Tower', 'DB_Tower', 'BeatTimer', '天塔之光_逐拍验收',
                       '6ES7 214-1BG40-0XB0', '6ES7 223-1PH32-0XB0', *symbols]:
            require(marker.encode('utf-8') in data, 'Archive missing ' + marker)
    with (PLC / 'V13整站编译记录.txt').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    require(rows[0][:4] == ['PLC_1', '', '0', '1'], 'First station compile totals')
    require([r[0] for r in rows if r[1].startswith('块已成功编译')] ==
            ['FB_Tower (FB1)', 'DB_Tower (DB1)', 'Main (OB1)'], 'Compiled blocks')
    require(any('保护等级' in r[1] for r in rows), 'Missing CPU warning')
    print('OK   V13 SP1 archive · CPU + SM · 19 symbol markers · initial compile transcript')


def check_cad(matrix):
    pages = ['E01','E02','E03','F01']
    with ZipFile(CAD/'TowerLight_A3.FCStd') as book:
        require(book.testzip() is None, 'CAD archive')
        doc = ET.fromstring(book.read('Document.xml'))
        drawings = [o.get('name') for o in doc.findall('Objects/Object') if o.get('type')=='TechDraw::DrawPage']
        require(drawings == ['Sheet_'+code for code in pages], 'CAD pages')
        for code in pages:
            root = ET.fromstring(book.read(code+'.svg'))
            require(root.get('viewBox') == '0 0 420 297', code)
            require(len([x for x in root.findall('.//{*}text') if any(k.endswith('}editable') for k in x.attrib)]) == 5, code)
            if code == 'E03':
                dots = [(float(c.get('cx')),float(c.get('cy'))) for c in root.findall('.//{*}circle') if c.get('r')=='1.5']
                expected = [(217+(n-1)*10,round(183-(12-i)*10.4,1)) for (n,i),value in matrix.items() if value]
                require(sorted(dots)==sorted(expected), 'E03 mark positions disagree with timing CSV')
    print('OK   4 A3 TechDraw pages · 20 title fields · E03 matches timing CSV')


def check():
    check_tia()
    pins = table(CAD / 'I_O分配.csv')
    plc = table(PLC / 'PLC变量对照.csv')
    tags = table(KV / '数据词典_按寄存器录入.csv')
    shapes = table(KV / '画面坐标_1024x720.csv')
    addr = {t['Name']: t['Address'].removeprefix('%') for t in plc}
    lamps = {f'HL{i}' for i in range(1, 13)}
    require(len(plc) == len(addr) == len(set(addr.values())) == 19, 'PLC symbols')
    check_project(addr)
    require(len(pins) == 14 and {r['符号'] for r in pins} == lamps | {'SB1','SB2'}, 'I/O symbols')
    for row in pins:
        require(addr[row['符号']] == row['地址'], row)
    commands = {'StartReq', 'StopReq'}
    expected = lamps | commands | {'Running', 'BeatNo', 'StopOK'}
    require(len(tags) == 17 and {r['变量名'] for r in tags} == expected, 'KingView symbols')
    for row in tags:
        key = row['变量名']
        require(addr[key].replace('MW', 'M') == row['寄存器'], row)
        require(row['数据类型'] == ('SHORT' if key == 'BeatNo' else 'BIT'), row)
        require(row['方向'] == ('写1' if key in commands else '只读'), row)
    require(Counter(r['变量'] for r in shapes) == Counter(expected) + Counter(lamps), 'HMI bindings')
    require(len({r['图素名'] for r in shapes}) == 29, 'HMI object IDs')
    for row in shapes:
        x, y, w, h = [int(row[s]) for s in ('左', '上', '宽', '高')]
        require(0 <= x < x+w <= 1024 and 0 <= y < y+h <= 720, row)
        require((x+w/2, y+h/2) == (int(row['中心X']),int(row['中心Y'])), row)
        target = row['变量']
        if target in commands:
            require(row['1或按下'] == r'\\本站点' + '\\' + target + '=1;', row)
        else:
            require('=' not in row['1或按下'], row)
    for name, size in [('天塔监控底图_1024x720', (1024,720)), ('启动_216x60',(216,60)), ('停止_216x60',(216,60))]:
        with (KV / (name+'.bmp')).open('rb') as f:
            header = f.read(26)
        require(header[:2] == b'BM' and struct.unpack_from('<ii', header, 18) == size, name)
    print('OK   14 I/O · 19 PLC symbols · 17 KingView tags · 29 bindings · 3 bitmaps')
    beats = table(CAD / '动作时序.csv')
    require(len(beats) == 12 and {row['灯号'] for row in beats} == lamps, 'Timing matrix')
    matrix = {}
    for row in beats:
        require(row['输出'] == addr[row['灯号']], row)
        for n in range(1,20):
            matrix[n,int(row['灯号'][2:])] = int(row[str(n)])
    require(len(matrix) == 228 and sum(matrix.values()) == 46, 'Matrix dimensions or pulse count')
    check_cad(matrix)
    ref = table(QA / '原图逐格比对.csv')
    require(len(ref) == 228 and {(int(r['拍号']),int(r['灯号'])) for r in ref} == set(matrix), 'Reference')
    for row in ref:
        value = matrix[int(row['拍号']),int(row['灯号'])]
        require(value == int(row['原图']) == int(row['人工转录']) == int(int(row['中心深色像素数']) > 4), row)
    trace = table(QA / '首轮输出实录_软件模型.csv')
    require(len(trace) == 19, 'Trace length')
    for n, row in enumerate(trace, 1):
        on = ' '.join(str(i) for i in range(1,13) if matrix[n,i])
        require(int(row['节拍']) == n and row['期望灯号'] == row['实际灯号'] == on, row)
    require({int(row['网络'][:2]) for row in table(PLC / '网络指令表.csv')} == set(range(1,24)), 'LAD networks')
    print('OK   228 cells · 46 marks · 19 beats · 23 networks', flush=True)
    subprocess.run([sys.executable, '-X', 'utf8', str(PLC/'verify_scl.py')], check=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization (-O).')
    check()

