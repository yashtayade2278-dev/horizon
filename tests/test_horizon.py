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
            with patch.object(h,'now',return_value=fake),patch.object(h,'collect',return_value=([row],{'id':'sample','ok':True})),patch.object(h,'enrich',return_value='off'):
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
if __name__=='__main__': unittest.main()
