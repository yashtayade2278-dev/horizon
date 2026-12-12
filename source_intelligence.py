"""Bounded public-source evidence collection. No aggregator decoding, credentials or paywall bypass."""
import re, urllib.parse, urllib.request, urllib.robotparser
from html.parser import HTMLParser
from urllib.error import HTTPError

HOSTS={'powerbi.microsoft.com','www.microsoft.com','learn.microsoft.com','blog.fabric.microsoft.com',
       'www.rbi.org.in','rbi.org.in','www.sebi.gov.in','sebi.gov.in','www.sec.gov',
       'www.federalreserve.gov','www.ifrs.org','www.iaasb.org','www.icai.org','icai.org',
       'www.mca.gov.in','www.nfra.gov.in','www.cbic.gov.in','www.incometax.gov.in',
       'openai.com','www.anthropic.com','blog.google','www.bis.org'}
AUTHORITIES={'rbi','reserve bank of india','sebi','securities and exchange board of india','icai',
             'nfra','mca','income tax department','ifrs foundation','iasb','iaasb','sec',
             'federal reserve','bis','microsoft','ms-powerbi','openai','anthropic'}
EVENT=re.compile(r'\b(consultation paper|draft regulation|circular|notification|amend(?:ment|s|ed)?|issues? (?:a )?(?:new )?(?:standard|guidance|rules?)|new accounting|new standard|effective date|introduces?|launch(?:es|ed)?|releases?|announces?|acquires?|adopts?|approval|deploys?|integration|launcher)\b',re.I)
SPECIFIC=re.compile(r'\b(IFRS|Ind AS|SEBI|RBI|regulat\w*|audit\w*|accounting|financial reporting|finance|Power BI|Excel|Power Query|tax|AI agent\w*)\b',re.I)
GENERIC=re.compile(r'\b(practical guide|complete guide|everything you need to know|what is|beginner.s guide|tips for|how to|webinar|seminar|sponsored)\b',re.I)
def safe_url(url):
    try:
        p=urllib.parse.urlsplit(url)
        return p.scheme=='https' and p.hostname in HOSTS and not p.username and not p.password and p.port in (None,443)
    except (ValueError,AttributeError): return False

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None

def fetch(url,limit=700000):
    if not safe_url(url): raise ValueError('unapproved URL')
    request=urllib.request.Request(url,headers={'User-Agent':'HorizonReader/1.2','Accept':'text/html,text/plain;q=0.8'})
    with urllib.request.build_opener(NoRedirect()).open(request,timeout=9) as response:
        if not safe_url(response.geturl()): raise ValueError('unapproved final URL')
        kind=response.headers.get_content_type()
        data=response.read(limit+1)
        if len(data)>limit: raise ValueError('document exceeds limit')
        return kind,data.decode(response.headers.get_content_charset() or 'utf-8',errors='replace')

class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.scope=0; self.block=0; self.parts=[]; self.current=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('article','main'): self.scope+=1
        if tag in ('script','style','nav','footer','aside','noscript'): self.block+=1
        if tag=='p' and self.scope and not self.block: self.current=[]
    def handle_data(self,data):
        if self.scope and not self.block: self.current.append(data)
    def handle_endtag(self,tag):
        if tag=='p' and self.scope and not self.block:
            t=' '.join(' '.join(self.current).split())
            if len(t)>=70: self.parts.append(t)
            self.current=[]
        if tag in ('article','main'): self.scope=max(0,self.scope-1); self.current=[]
        if tag in ('script','style','nav','footer','aside','noscript'): self.block=max(0,self.block-1)

def article_excerpt(raw,title):
    p=ArticleParser(); p.feed(raw)
    text=' '.join(p.parts)
    words=set(re.findall(r'[a-z0-9]{4,}',title.lower()))-{'with','from','that','this','will','into','your'}
    overlap=words.intersection(re.findall(r'[a-z0-9]{4,}',text.lower()))
    if len(p.parts)<2 or len(text)<300 or len(overlap)<min(2,len(words)) or not words: return ''
    return text[:1800]

def source_basis(row):
    if row.get('tier')=='publisher' and safe_url(row.get('url','')):
        return 'Direct publisher'
    if row.get('publisher','').strip().casefold() in AUTHORITIES:
        return 'Reported official publisher (discovery)'
    return 'Discovery feed'

def protected(row):
    title=row.get('title','')
    basis=source_basis(row)
    # An authority or direct publisher plus an explicit, relevant change is a preservation signal, not fact verification.
    return basis!='Discovery feed' and bool(EVENT.search(title) and SPECIFIC.search(title) and not GENERIC.search(title))

def attach_evidence(rows,limit=8):
    counts={'attempted':0,'article':0,'snippet':0,'headline':0}
    robots={}
    for row in rows:
        row['source_basis']=source_basis(row)
        row['evidence_status']='Headline only'
        summary=row.get('summary','')
        if row.get('tier')=='publisher' and summary and not summary.startswith('Headline only'):
            row['evidence_status']='Publisher RSS excerpt'; row['_evidence_text']=summary[:450]
        url=row.get('url','')
        if row['source_basis']=='Direct publisher' and counts['attempted']<limit:
            counts['attempted']+=1
            try:
                origin=urllib.parse.urlsplit(url)
                root=origin.scheme+'://'+origin.netloc
                if root not in robots:
                    rp=urllib.robotparser.RobotFileParser()
                    try:
                        _,rules=fetch(root+'/robots.txt',limit=100000)
                        rp.parse(rules.splitlines()); robots[root]=rp
                    except HTTPError as e:
                        robots[root]=True if e.code==404 else False
                    except Exception: robots[root]=False
                rule=robots[root]
                allowed=rule is True or (rule is not False and rule.can_fetch('HorizonReader',url))
                if allowed:
                    typ,raw=fetch(url)
                    excerpt=article_excerpt(raw,row.get('title','')) if typ=='text/html' else ''
                    if excerpt:
                        row['evidence_status']='Publisher page excerpt'
                        row['_evidence_text']=excerpt
            except Exception: pass
        counts['article' if row['evidence_status']=='Publisher page excerpt' else 'snippet' if row['evidence_status']=='Publisher RSS excerpt' else 'headline']+=1
    return counts
