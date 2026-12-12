import datetime as dt, json, pathlib, tempfile, unittest
from unittest.mock import patch
import horizon as h
class TestHorizon(unittest.TestCase):
    def setUp(self):
        self.source={'id':'sample','category':h.CATS[0],'tier':'discovery','query':'finance AI'}
        self.date=dt.date(2026,12,13)
        self.feed=b'''<rss><channel><item><title>AI agents for finance and accounting - Example Publisher</title><link>https://example.invalid/article</link><pubDate>Sun, 13 Dec 2026 00:00:00 GMT</pubDate><source>Example Publisher</source><description>ignored</description></item><item><title>Stock price target finance</title><link>https://example.invalid/noise</link><pubDate>Sun, 13 Dec 2026 00:00:00 GMT</pubDate></item></channel></rss>'''
    def test_filter_and_parse(self):
        rows=h.parse_feed(self.feed,self.source,self.date,7); self.assertEqual(len(rows),1); self.assertEqual(rows[0]['title'],'AI agents for finance and accounting'); self.assertEqual(rows[0]['tier'],'discovery'); self.assertIn('Headline only',rows[0]['summary'])
    def test_dedup(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]; self.assertTrue(h.duplicate(row,dict(row)))
    def test_dates(self):
        self.assertEqual(h.parse_feed(self.feed,self.source,dt.date(2026,12,25),7),[]); self.assertEqual(h.phase(dt.date(2027,9,1)),'Exam mode: archive only')
    def test_failed_coverage(self):
        with patch.object(h,'http',side_effect=TimeoutError):
            rows,status=h.collect(self.source,self.date,7); self.assertEqual(rows,[]); self.assertFalse(status['ok'])
    def test_same_day_rerun_and_render(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t); (root/'sources.json').write_text(json.dumps([self.source])); (root/'dashboard.html').write_text('<script type="application/json">__HORIZON_DATA__</script>'); row=h.parse_feed(self.feed,self.source,self.date,7)[0]; row['title']+=' </script>'; fake=dt.datetime(2026,12,13,8,tzinfo=h.IST)
            with patch.object(h,'now',return_value=fake),patch.object(h,'collect',return_value=([row],{'id':'sample','ok':True})),patch.object(h,'evaluate',return_value='off'):
                a=h.run(root); b=h.run(root); self.assertEqual(len(b['entries']),1); self.assertEqual(len(b['runs']),1); self.assertEqual(b['runs'][0]['daily_ids'],a['runs'][0]['daily_ids']); h.render(root,b); self.assertEqual((root/'docs/index.html').read_text().count('</script>'),1)
    def test_ai_no_key(self):
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':''}): self.assertEqual(h.enrich([{}]),'off: missing API key')
    def test_ai_http_error(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret','GEMINI_MODEL':'gemini-2.5-flash'}),patch.object(h,'http',side_effect=h.HTTPError('https://example.invalid',429,'Too Many Requests',{},None)):
            status=h.enrich([row])
            self.assertIn('HTTP 429',status)
            self.assertNotIn('test-secret',status)
            self.assertEqual(row['analysis'],'heuristic')
    def test_ai_model_discovery(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        models=json.dumps({'models':[{'name':'models/gemini-example-flash','supportedGenerationMethods':['generateContent']}]}).encode()
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret','GEMINI_MODEL':'gemini-2.5-flash'}),patch.object(h,'http',side_effect=[h.HTTPError('https://example.invalid',404,'Not Found',{},None),models]):
            status=h.enrich([row])
            self.assertIn('HTTP 404',status)
            self.assertIn('gemini-example-flash',status)
    def test_ai_success(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        response=json.dumps({'candidates':[{'content':{'parts':[{'text':json.dumps([{'id':row['id'],'why':'Potential control implications','action':'Awareness only'}])}]}}]}).encode()
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'http',return_value=response):
            self.assertEqual(h.enrich([row]),'used')
            self.assertTrue(row['analysis'].startswith('AI'))
    def test_ai_transient_retry(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        response=json.dumps({'candidates':[{'content':{'parts':[{'text':json.dumps([{'id':row['id'],'why':'Potential control implications','action':'Awareness only'}])}]}}]}).encode()
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'http',side_effect=[h.HTTPError('https://example.invalid',503,'Unavailable',{},None),response]) as call,patch.object(h.time,'sleep') as pause:
            self.assertEqual(h.enrich([row]),'used')
            self.assertEqual(call.call_count,2)
            pause.assert_called_once_with(5)
    def test_ai_persistent_transient_failure(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'http',side_effect=h.HTTPError('https://example.invalid',503,'Unavailable',{},None)) as call,patch.object(h.time,'sleep'):
            self.assertIn('HTTP 503',h.enrich([row]))
            self.assertEqual(call.call_count,3)
            self.assertEqual(row['analysis'],'heuristic')
    def ai_row(self,row,kind='development',scores=None,category=None):
        return {'id':row['id'],'category':category or h.CATS[1],'kind':kind,'scores':scores or [9,8,7,8,9],
                'reason':'Concrete change','why':'Potential reporting effects','action':'Awareness only'}
    def ai_response(self,rows):
        return {'candidates':[{'content':{'parts':[{'text':json.dumps(rows)}]}}]}
    def test_weighted_classification(self):
        one=h.parse_feed(self.feed,self.source,self.date,7)[0]
        two=dict(one,id='two',title='Practical guide to forensic accounting')
        three=dict(one,id='three',title='Generic promotional finance article')
        answers=[self.ai_row(one),self.ai_row(two,'background',[9,8,7,8,9],h.CATS[2]),self.ai_row(three,'noise',[10]*5)]
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response(answers)):
            self.assertEqual(h.evaluate([one,two,three]),'used')
        self.assertEqual(one['score'],82)
        self.assertEqual(one['classification'],'Must Know')
        self.assertEqual(two['classification'],'Worth Preserving')
        self.assertEqual(two['category'],h.CATS[2])
        self.assertEqual(three['classification'],'Noise')
        self.assertEqual(h.daily_selection([one,two,three]),[one])
    def test_invalid_batch_is_atomic(self):
        one=h.parse_feed(self.feed,self.source,self.date,7)[0]
        two=dict(one,id='two')
        before=dict(one)
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response([self.ai_row(one)])):
            self.assertIn('fallback',h.evaluate([one,two]))
        self.assertEqual(one,before)
        self.assertNotIn('classification',two)
    def test_fallback_does_not_promote_known_noise(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        noise=dict(row,id='noise',classification='Noise',evaluation_version=2,score=99)
        generic=dict(row,id='generic',title='Practical guide to finance and accounting',score=99)
        self.assertEqual(h.daily_selection([noise,generic,row],allow_fallback=True),[row])
    def test_archive_and_rejected_cache(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t)
            (root/'sources.json').write_text(json.dumps([self.source]))
            one=h.parse_feed(self.feed,self.source,self.date,7)[0]
            two=dict(one,id='two',url='https://example.invalid/two',title='Practical guide to forensic accounting')
            three=dict(one,id='three',url='https://example.invalid/three',title='Unrelated promotional investment guide')
            answers=[self.ai_row(one),self.ai_row(two,'background'),self.ai_row(three,'noise')]
            fake=dt.datetime(2026,12,13,8,tzinfo=h.IST)
            with patch.object(h,'now',return_value=fake),patch.object(h,'collect',return_value=([one,two,three],{'id':'sample','ok':True})),patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response(answers)) as request:
                a=h.run(root); b=h.run(root)
            self.assertEqual({x['id'] for x in a['entries']},{one['id'],two['id']})
            self.assertEqual([x['id'] for x in a['rejected']],['three'])
            self.assertEqual(a['runs'][-1]['daily_ids'],[one['id']])
            self.assertEqual(b['runs'][-1]['daily_ids'],[one['id']])
            self.assertEqual(request.call_count,1)
    def test_zero_limit(self):
        self.assertEqual(h.rank([{}],0),[])
    def test_structured_evaluation_schema_and_normalization(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        response=self.ai_row(row,kind=' Development ',scores=[9.0,8.0,7.0,8.0,9.0],category='finance & accounting')
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response([response])) as request:
            self.assertEqual(h.evaluate([row]),'used')
        schema=request.call_args.args[2]['generationConfig']['responseSchema']
        self.assertEqual(schema['items']['properties']['scores']['minItems'],5)
        self.assertEqual(row['classification'],'Must Know')
        self.assertEqual(row['score_breakdown'],[9,8,7,8,9])
        self.assertEqual(row['category'],h.CATS[1])
    def test_invalid_score_diagnostic(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        response=self.ai_row(row,scores=[9,11,7,8,9])
        before=dict(row)
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response([response])):
            self.assertEqual(h.evaluate([row]),'fallback: invalid AI score value')
        self.assertEqual(row,before)
if __name__=='__main__': unittest.main()
