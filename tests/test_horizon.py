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
    def test_non_feed_xml_not_counted_as_coverage(self):
        with patch.object(h,'http',return_value=b'<html><body>not a feed</body></html>'):
            rows,status=h.collect(self.source,self.date,7)
        self.assertFalse(status['ok'])
        self.assertEqual(rows,[])
    def test_authority_preservation_safeguard(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        row.update(title='SEBI consultation paper on regulation of ESG ratings',publisher='SEBI')
        reply=self.ai_row(row,kind='noise',scores=[3,3,3,3,3],category=h.CATS[4])
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response([reply])):
            self.assertEqual(h.evaluate([row]),'used')
        self.assertEqual(row['classification'],'Worth Preserving')
        self.assertTrue(row['source_safeguard'])
        self.assertEqual(h.daily_selection([row]),[])
    def test_authoritative_meaningful_development(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        row.update(title='SEBI consultation paper on regulation of ESG ratings',publisher='SEBI')
        reply=self.ai_row(row,scores=[6,7,7,6,6],category=h.CATS[4])
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response([reply])):
            self.assertEqual(h.evaluate([row]),'used')
        self.assertEqual(row['classification'],'Must Know')
    def test_source_url_safety(self):
        for url in ['http://www.sebi.gov.in/foo','https://www.sebi.gov.in.evil.test/a','https://www.sebi.gov.in@evil.test/a','https://www.sebi.gov.in:8080/a','https://127.0.0.1/a','https://news.google.com/rss/articles/opaque']:
            self.assertFalse(h.si.safe_url(url))
        self.assertTrue(h.si.safe_url('https://www.sebi.gov.in/a'))
    def test_source_evidence_and_robots(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        row.update(url='https://www.sebi.gov.in/a',publisher='SEBI',tier='publisher',title='SEBI financial regulation consultation')
        paragraph='SEBI issued a financial regulation consultation. ' * 5
        raw='<main><article><p>'+paragraph+'</p><p>'+paragraph+'</p></article></main>'
        with patch.object(h.si,'fetch',side_effect=[('text/plain','User-agent: *\nAllow: /'),('text/html',raw)]) as f:
            counts=h.si.attach_evidence([row])
        self.assertEqual(f.call_count,2)
        self.assertEqual(counts['article'],1)
        self.assertEqual(row['evidence_status'],'Publisher page excerpt')
        self.assertIn('consultation',row['_evidence_text'])
        row.pop('_evidence_text')
        with patch.object(h.si,'fetch',return_value=('text/plain','User-agent: *\nDisallow: /')) as f:
            counts=h.si.attach_evidence([row])
        self.assertEqual(f.call_count,1)
        self.assertEqual(counts['article'],0)
        self.assertNotIn('_evidence_text',row)
    def test_discovery_does_not_fetch_opaque_link(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        row.update(url='https://news.google.com/rss/articles/opaque',publisher='SEBI')
        with patch.object(h.si,'fetch') as f:
            counts=h.si.attach_evidence([row])
        f.assert_not_called()
        self.assertEqual(counts['headline'],1)
        self.assertEqual(row['source_basis'],'Reported official publisher (discovery)')
    def test_blank_optional_ai_commentary_is_accepted(self):
        row=h.parse_feed(self.feed,self.source,self.date,7)[0]
        response=self.ai_row(row)
        response['why']=''
        response.pop('action')
        response['reason']=None
        with patch.dict(h.os.environ,{'GEMINI_API_KEY':'test-secret'}),patch.object(h,'gemini_request',return_value=self.ai_response([response])) as request:
            self.assertEqual(h.evaluate([row]),'used')
        self.assertEqual(row['classification'],'Must Know')
        self.assertEqual((row['why'],row['action'],row['selection_reason']),('','',''))
        self.assertEqual(set(request.call_args.args[2]['generationConfig']['responseSchema']['items']['required']),{'id','category','kind','scores'})
    def test_rbi_fallback_does_not_count_as_direct_coverage(self):
        source={'id':'rbi-direct','category':h.CATS[4],'tier':'publisher','url':'https://www.rbi.org.in/feed','publisher':'Reserve Bank of India','fallback_query':'site:rbi.org.in circular'}
        with patch.object(h,'http',side_effect=[b'<html>unclosed',self.feed]) as fetch:
            rows,status=h.collect(source,self.date,7)
        self.assertFalse(status['ok'])
        self.assertEqual(status['error'],'Invalid RSS/XML')
        self.assertTrue(status['fallback']['ok'])
        self.assertEqual(status['fallback']['eligible'],len(rows))
        self.assertEqual(fetch.call_count,2)
        self.assertTrue(all(x['tier']=='discovery' and x['source_id']=='rbi-direct-fallback' for x in rows))
    def test_rbi_double_failure_and_direct_success(self):
        source=dict(self.source,id='rbi-direct',url='https://www.rbi.org.in/feed',tier='publisher',fallback_query='site:rbi.org.in circular')
        with patch.object(h,'http',side_effect=[TimeoutError,TimeoutError]):
            rows,status=h.collect(source,self.date,7)
        self.assertEqual(rows,[])
        self.assertFalse(status['ok'])
        self.assertFalse(status['fallback']['ok'])
        with patch.object(h,'http',return_value=self.feed) as fetch:
            rows,status=h.collect(source,self.date,7)
        self.assertTrue(status['ok'])
        self.assertNotIn('fallback',status)
        self.assertEqual(fetch.call_count,1)
if __name__=='__main__': unittest.main()
