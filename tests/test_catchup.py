import datetime as dt
import json
import unittest
from unittest.mock import Mock,patch
import catchup as c

class TestCatchup(unittest.TestCase):
    def setUp(self):
        self.day=dt.date(2026,12,13)
        self.rows=[
            {'id':'a','title':'Accounting change','published':'2026-12-10','category':'Finance & Accounting','score':80,'classification':'Must Know','url':'https://example.invalid/a'},
            {'id':'b','title':'Audit technology','published':'2026-12-11','category':'Audit & Risk','score':70,'classification':'Worth Preserving','url':'https://example.invalid/b'},
            {'id':'noise','published':'2026-12-10','classification':'Noise','url':'https://example.invalid/n'},
            {'id':'early','published':'2026-11-30','url':'https://example.invalid/e'},
            {'id':'future','published':'2027-12-01','url':'https://example.invalid/f'}]
        self.state={'entries':self.rows,'runs':[{'date':'2026-12-13','successful':17,'total':18}],'reports':{}}
    def test_rolling_window(self):
        d,rows=c.build_base(self.state,self.day)
        self.assertEqual({x['id'] for x in rows},{'a','b','early'})
        self.assertEqual(d['scope'],'rolling-365')
        self.assertEqual(d['end'],'2026-12-13')
        self.assertEqual(d['coverage']['days_in_period'],365)
        self.assertEqual(d['coverage']['days_logged'],1)
        later,_=c.build_base(self.state,dt.date(2027,12,2))
        self.assertFalse(later['complete'])
        self.assertEqual(later['end'],'2027-12-02')
        self.assertEqual(later['archive_count'],3)
    def test_month_representation_and_cap(self):
        rows=[]
        for m in range(1,13):
            for n in range(8):
                rows.append({'id':f'{m}-{n}','published':f'2027-{m:02d}-01','score':n,'category':'Finance'})
        sample=c.select_sample(rows)
        self.assertEqual(len(sample),48)
        self.assertEqual(len({x['published'][:7] for x in sample}),12)
        self.assertEqual(len({x['id'] for x in sample}),48)
    def test_citation_and_roadmap_validation(self):
        good={'section':'Major developments','title':'Accounting change','text':'Review the reported development.','ids':['a'],'stage':''}
        bad=dict(good,title='Unsupported',ids=['noise'])
        plan={'section':'Learning roadmap','title':'Audit practice','text':'After exams, examine the change.','ids':['b'],'stage':'Days 1–7'}
        duplicate=dict(plan,title='Duplicate stage')
        self.assertEqual(c.validate([good,bad,plan,duplicate],self.rows[:2]),[good,plan])
        with self.assertRaises(ValueError):
            c.validate([bad],self.rows[:2])
    def test_perpetual_monthly_refresh_and_migration(self):
        old={'scope':c.SCOPE,'mode':'AI','generated_on':'2026-12-13','last_attempt':'2026-12-13','complete':False}
        self.assertFalse(c.due(old,dt.date(2026,12,20)))
        self.assertTrue(c.due(old,dt.date(2027,1,1)))
        self.assertTrue(c.due(old,dt.date(2027,12,1)))
        self.assertTrue(c.due(dict(old,complete=True),dt.date(2028,1,1)))
        self.assertTrue(c.due({'mode':'AI','generated_on':'2026-12-13'},self.day))
        self.assertFalse(c.due(dict(old,last_attempt='2027-01-01',refresh_status='failed'),dt.date(2027,1,2)))
    def test_legacy_dossier_retained(self):
        original={'start':'2026-12-01','end':'2026-12-13','mode':'AI','items':[]}
        self.state['dossier']=original
        with patch.dict(c.os.environ,{'GEMINI_API_KEY':''}):
            self.assertEqual(c.refresh(self.state,self.day,Mock()),'Archive overview')
        self.assertEqual(self.state['legacy_dossier'],original)
        self.assertEqual(self.state['dossier']['scope'],c.SCOPE)
    def test_generation_and_preserve_on_failure(self):
        answer=[{'section':'Audit & risk','title':'Audit technology','text':'Consider the reported change in review procedures.','ids':['b'],'stage':''}]
        response={'candidates':[{'content':{'parts':[{'text':json.dumps(answer)}]}}]}
        call=Mock(return_value=response)
        with patch.dict(c.os.environ,{'GEMINI_API_KEY':'fake'}):
            self.assertEqual(c.refresh(self.state,self.day,call),'AI')
            self.assertEqual(c.refresh(self.state,self.day,call),'cached')
            call.side_effect=TimeoutError
            self.assertEqual(c.refresh(self.state,dt.date(2027,1,1),call),'kept previous dossier')
            self.assertEqual(self.state['dossier']['items'],answer)
            self.assertEqual(self.state['dossier']['end'],'2026-12-13')
            self.assertEqual(c.refresh(self.state,dt.date(2027,1,2),call),'cached')
        self.assertEqual(call.call_count,2)
    def test_no_ai_fallback(self):
        call=Mock()
        with patch.dict(c.os.environ,{'GEMINI_API_KEY':''}):
            self.assertEqual(c.refresh(self.state,self.day,call),'Archive overview')
        self.assertEqual(self.state['dossier']['archive_count'],3)
        self.assertEqual(self.state['dossier']['items'],[])
        call.assert_not_called()

if __name__=='__main__':
    unittest.main()
