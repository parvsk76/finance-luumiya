import re,glob,json,os,html
sm=re.findall(r'<loc>([^<]+)</loc>',open('sitemap.xml').read())
print('sitemap urls',len(sm),'dups',len(sm)-len(set(sm)))
can={};bad=[];low=[]
files=sorted(glob.glob('*.html')+glob.glob('calculators/*.html'))
for f in files:
    s=open(f,encoding='utf-8').read()
    if f.startswith('google'): continue
    m=re.search(r'<main.*?</main>',s,re.S); b=m.group(0)
    w=len(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style).*?</\1>','',b,flags=re.S)).split())
    c=re.search(r'rel="canonical" href="([^"]+)"',s).group(1); ni='noindex' in s[:s.find('</head>')]
    t=re.search(r'<title>(.*?)</title>',s).group(1); d=re.search(r'name="description" content="([^"]*)"',s).group(1)
    h1=len(re.findall(r'<h1',s))
    if not ni:
        can[f]=c
        if c not in sm: bad.append((f,'canon not in sitemap',c))
    if c.endswith('.html'): bad.append((f,'html canon'))
    if h1!=1: bad.append((f,'h1',h1))
    if len(t)>70: bad.append((f,'title long',len(t)))
    if len(d)<80: bad.append((f,'desc short',len(d)))
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
        try: json.loads(j)
        except Exception as e: bad.append((f,'json',str(e)))
    for h in re.findall(r'href="(/[^"#?]*)',s):
        p=h.strip('/')
        if h=='/' or p in('api',): continue
        if not(os.path.exists(p+'.html') or os.path.exists(p)): bad.append((f,'broken',h))
    if '.html"' in re.sub(r'google4a0[^"]*','',s): bad.append((f,'.html link present'))
    # faq match
    qs=re.findall(r'"@type":"Question","name":"',s); dts=len(re.findall(r'<details',s))
    if qs and len(qs)!=dts: bad.append((f,'faq mismatch',len(qs),dts))
    if not ni and w<900: low.append((f,w))
    print(f"{f:44}{w:5} t={len(t)} d={len(d)}")
for u in sm:
    p=u.replace('https://finance.luumiya.com','').strip('/') or 'index'
    if not os.path.exists(p+'.html'): bad.append(('sitemap missing file',u))
print('ISSUES',sorted(set(map(str,bad)))[:40]); print('LOW<900',low)
