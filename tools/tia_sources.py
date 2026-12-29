"""V13 project inputs. No PLC connections or installed engineering software required."""
import csv
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent.parent
PLC = ROOT / '03 博途程序'
TAG_FILE = 'TowerLight_V13.xlsx'
SOURCE_FILE = 'TowerLight_Main.scl'
HEADER = ['Name', 'Path', 'Data Type', 'Logical Address', 'Comment', 'Hmi Visible', 'Hmi Accessible']
ADDENDUM = '''
DATA_BLOCK "DB_Tower"
{ S7_Optimized_Access := 'TRUE' }
VERSION : 1.0
NON_RETAIN
"FB_Tower"
BEGIN
END_DATA_BLOCK

ORGANIZATION_BLOCK "Main"
VERSION : 1.0
BEGIN
   // Program cycle. Call exactly once in a new training project.
   "DB_Tower"();
END_ORGANIZATION_BLOCK
'''
NOTICE = '''// For a NEW OFFLINE practice project with an empty Main [OB1] only.
// Import TowerLight_V13.xlsx first. Generating blocks can replace existing blocks.
// Do not combine this program with another writer for the same outputs.

'''


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def read_sheet(path):
    """Read saved values and exact headers. Reject formulas, links and extra sheets."""
    with ZipFile(path) as z:
        require(z.testzip() is None, 'Invalid workbook container')
        require(not any('vbaProject' in s or 'externalLinks' in s for s in z.namelist()), 'Unexpected workbook links or macros')
        def xml(path):
            return ET.fromstring(z.read('xl/' + path))
        tabs = xml('workbook.xml').findall('.//{*}sheet')
        require([t.get('name') for t in tabs] == ['PLC Tags'], 'Expected the single PLC Tags sheet')
        require('docprops/custom.xml' in z.namelist(), 'Missing native TIA version metadata')
        metadata = ET.fromstring(z.read('docprops/custom.xml'))
        require(metadata.findtext("./{*}property[@name='TIA_Version']/{*}lpwstr") == '1.0', 'Unexpected TIA version')
        strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            strings = [''.join(t.itertext()) for t in xml('sharedStrings.xml').findall('{*}si')]
        sheet = xml('worksheets/sheet1.xml')
        require(not sheet.findall('.//{*}f') and not sheet.findall('.//{*}mergeCell'), 'PLC import expects a plain rectangular table')
        require(not sheet.findall('.//{*}hyperlink'), 'Unexpected hyperlink')
        rows = []
        for index, row in enumerate(sheet.findall('{*}sheetData/{*}row'), 1):
            cells = row.findall('{*}c')
            require([cell.get('r') for cell in cells] == [letter + str(index) for letter in 'ABCDEFG'], 'Missing or extra cells at row '+str(index))
            values = []
            for cell in cells:
                kind = cell.get('t')
                require(kind == 's', 'Expected a V13 shared-string cell at ' + cell.get('r'))
                v = cell.findtext('{*}v')
                require(v and v.isdecimal() and int(v) < len(strings), 'Invalid shared string index')
                values.append(strings[int(v)])
            rows.append(values)
        return rows


def inputs(plc=PLC):
    with (plc/'PLC变量对照.csv').open(encoding='utf-8-sig', newline='') as stream:
        points = list(csv.DictReader(stream))
    expected = [HEADER] + [[p['Name'], 'TowerLight', p['Data type'], p['Address'], p['Comment'], 'True', 'True'] for p in points]
    actual = read_sheet(plc/TAG_FILE)
    require(len(actual) == len(expected) == 20, 'Expected header and 19 PLC tags')
    for i, (found, spec) in enumerate(zip(actual, expected), 1):
        require(found == spec, 'PLC Tags and CSV differ at row ' + str(i))
    bank = {row[3]:row[0] for row in actual[1:]}
    require(len(bank)==len(set(bank.values()))==19, 'Duplicate tag name or address')
    for p in points:
        require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', p['Name']), p)
        require(p['Data type'] == ('Word' if p['Address'] == '%MW104' else 'Bool'), p)
    return bank


def make_source(plc=PLC):
    bank = inputs(plc)
    fb = (plc/'FB_Tower.scl').read_text(encoding='ascii')
    require(fb.startswith('FUNCTION_BLOCK "FB_Tower"') and fb.rstrip().endswith('END_FUNCTION_BLOCK'), 'Invalid FB boundary')
    require('BeatTimer : TON_TIME;' in fb and fb.count('#BeatTimer(')==1, 'V13 multi-instance timer')
    address = r'%(?:[IQM]\d+\.\d+|MW\d+)\b'
    hits = re.findall(address, fb)
    require(set(hits)==set(bank), 'FB addresses and imported tags differ')
    labeled = re.sub(address, lambda m: '"'+bank[m.group()]+'"', fb)
    require('%' not in labeled, 'Unconverted absolute address')
    restored = labeled
    for addr, name in bank.items():
        restored = restored.replace('"'+name+'"', addr)
    require(restored==fb, 'Symbol substitution changed logic')
    for i in range(1,13):
        require(labeled.count('"HL'+str(i)+'" :=')==1, 'Duplicate or missing output coil')
    return (NOTICE+labeled.rstrip()+'\n'+ADDENDUM).replace('\n','\r\n').encode('ascii')


def check(plc=PLC):
    expected = make_source(plc)
    source = (plc/SOURCE_FILE).read_bytes()
    require(source==expected, 'TowerLight_Main.scl differs from the checked FB, DB or Main call')
    require(source.count(b'"DB_Tower"();')==1, 'Expected one DB instance call')
    print('OK   V13 PLC Tags A1:G20 · symbolic FB matches absolute FB · one DB_Tower call', flush=True)


if __name__ == '__main__':
    destination = ROOT/'build'/'materials'/'03 博途程序'/SOURCE_FILE
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(make_source())
    print(destination)

