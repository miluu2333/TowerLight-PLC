"""Generated samples for tests only. Nothing here is a measurement."""
import csv
import io
from pathlib import Path
import sys
import unittest
import re

root = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'05 调试与答辩'))
sys.path.insert(0,str(root/'03 博途程序'))
import check_trace as trace
import verify_scl as plc


def test_data():
    machine = plc.Unit(dt=10)
    rows = []
    for t in range(0,23001,10):
        beat,lamps = machine.scan(start=500<=t<700,ok=not 22000<=t<22500)
        if t%100==0:
            rows.append([t,beat,int(machine.m['M102_0']),int(machine.m['M102_1'])]+[int(i in lamps) for i in range(1,13)])
    return rows


def encode(data, time_label='Time [ms]', sep=';', tags=trace.TAGS):
    output=io.StringIO()
    writer=csv.writer(output,delimiter=sep)
    writer.writerow(['离线单元测试'])
    writer.writerow([time_label]+tags)
    writer.writerows(data)
    return output.getvalue()


class TraceTests(unittest.TestCase):
    def test_commissioning_steps(self):
        text=(root/'05 调试与答辩'/'上机验收.md').read_text(encoding='utf-8-sig')
        steps=re.findall(r'^\| 00:00:(\d\d)\.(\d\d) \| (SB[12]) \| (TRUE|FALSE) \|',text,re.M)
        self.assertEqual(len(steps),12)
        schedule={int(s)*1000+int(cs)*10:(name,state=='TRUE') for s,cs,name,state in steps}
        firsts={500:1,700:1,22000:0,22500:0,23000:1,23500:0,24000:0,24500:0,25000:1,25200:1,25500:0,26000:0}
        self.assertEqual(set(schedule),set(firsts))
        for dt in (1,7,10,23):
            fields=dict(SB1=False,SB2=True)
            changes=iter(schedule)
            nxt=next(changes,None)
            states=[]
            samples=[]
            machine=plc.Unit(dt)
            for ms in range(0,26500,dt):
                at=None
                if nxt is not None and ms>=nxt:
                    name,state=schedule[nxt]
                    fields[name]=state
                    at=nxt
                    nxt=next(changes,None)
                beat,lamps=machine.scan(start=fields['SB1'],ok=fields['SB2'])
                if at is not None:
                    self.assertEqual(beat,firsts[at],(dt,ms,fields))
                if ms<22000 and (not states or beat!=states[-1]):
                    states.append(beat)
                if ms//50!=(ms-dt)//50:
                    samples.append([ms,beat,int(machine.m['M102_0']),int(machine.m['M102_1'])]+[int(i in lamps) for i in range(1,13)])
            self.assertEqual(states[:21],[0]+list(range(1,20))+[1])
            rc,info=trace.evaluate(encode(samples))
            self.assertEqual(rc,0,info)

    def test_data_variants(self):
        data=test_data()
        for delimiter in (';', ',', '\t'):
            rc, lines=trace.evaluate(encode(data,sep=delimiter))
            self.assertEqual(rc,0,lines)
        text=[[f'{r[0]/1000:.2f}'.replace('.',','),f'W#16#{r[1]:04X}']+[str(bool(v)) for v in r[2:]] for r in data]
        rc,lines=trace.evaluate(encode(text,'Time [s]'))
        self.assertEqual(rc,0,lines)

    def test_broken_lamp(self):
        data=test_data()
        row=next(r for r in data if r[1]==16)
        row[4]=1
        with self.assertRaisesRegex(ValueError,'第 16 拍'):
            trace.evaluate(encode(data))

    def test_stop_and_feedback(self):
        for column in (2,3):
            data=test_data()
            data[10][column]=0
            with self.assertRaises(ValueError):
                trace.evaluate(encode(data))

    def test_discontinuous(self):
        data=[r for r in test_data() if r[1]!=16]
        with self.assertRaisesRegex(ValueError,'跳到'):
            trace.evaluate(encode(data))

    def test_incomplete_slow_or_sparse(self):
        data=test_data()
        for sample in (data[:80],data[:-15],data[::5],[[row[0]*2]+row[1:] for row in data]):
            self.assertEqual(trace.evaluate(encode(sample))[0],2)

    def test_start_and_first_cycle_must_belong_to_one_run(self):
        truth=trace.expected()
        # A complete period captured mid-run followed by a short restart
        # does not show a complete cycle after an observed start.
        beats=[19]+[b for b in [*range(1,20),1] for _ in range(10)]+[0,0,1,0]
        data=[[t*100,b,int(b>0),1]+[int(k in truth[b]) for k in trace.LAMPS]
              for t,b in enumerate(beats)]
        rc,info=trace.evaluate(encode(data))
        self.assertEqual(rc,2,info)
        self.assertIn('同一次运行',info[-1])
        offset=data[-1][0]+100
        data.extend([[r[0]+offset]+r[1:] for r in test_data()])
        self.assertEqual(trace.evaluate(encode(data))[0],0)

    def test_distant_sample_gap_cannot_hide_short_or_long_beat(self):
        for shift in (-200,250):
            rows=[]
            for t,*values in test_data():
                if t==21500:
                    continue
                delta=shift*min(1,max(0,(t-500)/1000))
                rows.append([t+delta,*values])
            rc,info=trace.evaluate(encode(rows))
            self.assertEqual(rc,2,info)
            self.assertIn('第 1 拍间隔',info[-1])

    def test_column_shift_and_wrong_type(self):
        for invalid in ('TRUE','1 0'):
            data=test_data()
            data[5][1]=invalid
            with self.assertRaisesRegex(ValueError,'格式错误'):
                trace.evaluate(encode(data))
        data=test_data()
        data[0].append(0)
        with self.assertRaisesRegex(ValueError,'列数'):
            trace.evaluate(encode(data))

    def test_bad_data_or_duplicate_column(self):
        for index,bad in ((0,100),(1,20),(3,2),(4,''),(0,'nan')):
            data=test_data()
            data[3][index]=bad
            with self.assertRaises(ValueError):
                trace.evaluate(encode(data))
        with self.assertRaises(ValueError):
            trace.evaluate(encode(test_data(),tags=trace.TAGS+['HL12']))


if __name__=='__main__':
    unittest.main()

