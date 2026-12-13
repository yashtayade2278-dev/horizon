import datetime as dt
import json
import unittest
from unittest.mock import patch,Mock
import knowledge_synthesis as k

class TestKnowledgeSynthesis(unittest.TestCase):
    def setUp(self):
        self.day=dt.date(2026,12,13) # Sunday
        self.state={'entries':[
            {'id':'a','title':'Accounting standards update','published':'2026-12-10','category':'Finance & Accounting','score':90,'classification':'Must Know','url':'https://example.invalid/a'},
            {'id':'b','title':'Audit technology changes','published':'2026-12-11','category':'Audit & Risk','score':75,'classification':'Worth Preserving','url':'https://example.invalid/b'},
            {'id':'c','title':'New Sunday development','published':'2026-12-13','category':'AI & Automation','score':88,'classification':'Must Know','url':'https://example.invalid/c'},
            {'id':'noise','published':'2026-12-10','category':'AI & Automation','classification':'Noise','url':'https://example.invalid/n'},
            {'id':'future','published':'2026-12-15','category':'AI & Automation','url':'https://example.invalid/f'}],
            'runs':[{'date':'2026-12-13','successful':17,'total':18,'fallback_reached':1}]}
    def test_reporting_windows_and_filters(self):
        due=k.prepare(self.state,self.day)
        self.assertEqual(len(due),2)
        week,month=due
        self.assertEqual((week['start'],week['end']),('2026-12-06','2026-12-12'))
        self.assertEqual({x['id'] for x in week['sources']},{'a','b'})
        self.assertEqual({x['id'] for x in month['sources']},{'a','b','c'})
        self.assertEqual(month['coverage']['partial_days'],1)
        self.assertEqual(week['coverage']['days_logged'],0)
    def test_validate_grounded_theme_and_omit_unallowed(self):
        week=k.prepare(self.state,self.day)[0]
        good={'kind':'Theme','title':'Control changes','text':'Both developments raise a question about audit evidence.','ids':['a','b']}
        bad=dict(good,title='Unsupported',ids=['a','c'])
        result=k.validate([{'key':week['key'],'insights':[good,bad]}],[week],self.day)
        self.assertEqual(result[week['key']],[good])
        with self.assertRaises(ValueError):
            k.validate([{'key':week['key'],'insights':[bad]}],[week],self.day)
    def test_generate_two_reports_once(self):
        def fake(model,key,request):
            payload=json.loads(request['contents'][0]['parts'][0]['text'].split(' DATA: ',1)[1])
            reports=[{'key':p['key'],'insights':[{'kind':'Theme','title':'Evidence and controls','text':'Consider changes to review procedures.','ids':['a','b']}]} for p in payload['reports']]
            return {'candidates':[{'content':{'parts':[{'text':json.dumps(reports)}]}}]}
        call=Mock(side_effect=fake)
        with patch.dict(k.os.environ,{'GEMINI_API_KEY':'fake'}):
            self.assertIn('2/2',k.refresh(self.state,self.day,call))
            self.assertEqual(k.refresh(self.state,self.day,call),'cached')
            self.assertEqual(k.refresh(self.state,self.day+dt.timedelta(days=1),call),'cached')
        self.assertEqual(call.call_count,1)
        self.assertTrue(all(x['mode']=='AI' for x in self.state['reports'].values()))
    def test_fallback_and_recovery(self):
        call=Mock(side_effect=TimeoutError)
        with patch.dict(k.os.environ,{'GEMINI_API_KEY':'fake'}):
            k.refresh(self.state,self.day,call)
            self.assertEqual(k.refresh(self.state,self.day,call),'cached')
        self.assertTrue(all(x['mode']=='Archive overview' for x in self.state['reports'].values()))
        self.assertEqual(len(k.prepare(self.state,self.day+dt.timedelta(days=1))),2)
        self.assertEqual(call.call_count,1)
    def test_month_rollover_and_exam_exploration(self):
        self.state['reports']={'monthly:2026-12':{'key':'monthly:2026-12','kind':'monthly','complete':False,'generated_on':'2026-12-27','mode':'AI'}}
        due=k.prepare(self.state,dt.date(2027,1,1))
        month=next(p for p in due if p['key']=='monthly:2026-12')
        self.assertTrue(month['complete'])
        self.assertEqual(month['end'],'2026-12-31')
        week=k.prepare(self.state,self.day)[0]
        good={'kind':'Interview topic','title':'Audit evidence','text':'What evidence is appropriate?','ids':['b']}
        bad={'kind':'Practical exploration','title':'Optional test','text':'Test for 60 minutes.','ids':['a']}
        res=k.validate([{'key':week['key'],'insights':[good,bad]}],[week],dt.date(2027,9,1))
        self.assertEqual(res[week['key']],[good])

    def test_monthly_exploration_is_not_tied_to_exam_calendar(self):
        month=next(p for p in k.prepare(self.state,self.day) if p['kind']=='monthly')
        item={'kind':'Practical exploration','title':'Optional analysis','text':'Try a 30-minute review of the change.','ids':['a']}
        result=k.validate([{'key':month['key'],'insights':[item]}],[month],dt.date(2028,1,1))
        self.assertEqual(result[month['key']],[item])

if __name__=='__main__':
    unittest.main()
