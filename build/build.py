#!/usr/bin/env python3
"""카드결 정적 페이지 만들기. 실행: python3 build/build.py (Node 필요)"""
import re,json,html,shutil,hashlib,subprocess,sys
from pathlib import Path
B=Path(__file__).parent;ROOT=B.parent;sys.path.insert(0,str(B))
from data import CATS,PROF,ISS,D,SH,NOMIN_ADD,GRADE,STAT
URL='https://card-gyeol.vercel.app/';NAME='카드결';MAIL='yjw2172@naver.com'
NAVER='c362f10dd5e676268b674b638fd51f48fec70ab8';PUB='ca-pub-2557338953436433'
DATE='2026-12-26';DATEK='2026년 12월 26일'
esc=lambda s:html.escape(str(s),quote=True)
rd=lambda f:(B/'content'/f).read_text()
BASE=json.loads(rd('base.json'));SRCCARDS={c['id']:c for c in json.loads(rd('base_cards.json'))}
GL=[l.split('|',1) for l in rd('gloss.txt').splitlines() if l]
CN={c[0]:c[1] for c in CATS}
def feek(n):
    return f'{n//10000}만원' if n%10000==0 else f'{n//10000}만 {n%10000//1000}천원' if n>10000 else f'{n//1000}천원'
won=lambda n:f'{round(n):,}원'
CATN={'twenties':'20대 추천','new':'최신 출시','no-min':'무실적','lifestyle':'생활 밀착형','fuel':'주유 특화','transit':'대중교통','overseas':'해외겸용'}
def josa(w,a,b):
    c=ord(w[-1])-0xAC00;return w+(a if (c%28 if 0<=c<11172 else w[-1] in '013678LMNlmn') else b)
# ---------- 카드 정리 ----------
CARDS=[]
for i,b in SRCCARDS.items():
    d=D[i];cats=list(b['categories'])+(['no-min'] if i in NOMIN_ADD else [])
    fees=d.get('fees') or [(f['brand'],f['fee']) for f in b['annual_fee']]
    exc=d.get('exc') or b['exclude_note'].split(' (')[0].replace('·',', ').replace('카드사 상품설명서 확인 필요','')
    exc=exc.replace('L.POINT 적립 서비스 미제공(할인 특화 카드), ','').replace('·',', ')
    if i=='kb-cheongchun-toktok':exc+=', 대중교통(승인 없이 청구된 요금)'
    T=d['T'];dx=d.get('dx')
    dxt='실적 조건 없음' if not T else '빠짐 (할인받은 결제 전체)' if dx else '빠지지 않음 (제외 목록에 없음)' if i.startswith('shinhan') and d['g']=='A' else '미확인'
    if i=='kb-wesh-all':dxt='자동납부 할인받은 결제만 빠짐'
    if i.startswith('samsung-id-select'):dxt='선택 할인받은 결제만 빠짐' if i!='samsung-id-select-all' else '빠짐 (선택 할인받은 결제 전체)'
    iss=i.split('-')[0]
    CARDS.append(dict(id=i,n=b['name'],iss=ISS[iss][0],ik=iss,col=ISS[iss][1],cats=cats,fees=fees,fee=min(f for _,f in fees),T=T,st=d['st'],g=d['g'],gt=GRADE[d['g']][0],tag=d['tag'],
        rows=[r.split('|') for r in d['rows']],win=d['win'],lose=d['lose'],note=d['note'],src=d['src'],skip=d.get('skip'),stop=d.get('stop'),alt=d.get('alt'),exc=exc,dxt=dxt,nomin='no-min' in cats,
        brand=d.get('brand') or (b['intl_brand'] if '확인 필요' not in b['intl_brand'] else '미확인'),apply=d.get('apply') or d['src'][0][1],ah=d.get('ah'),
        **{k:d[k] for k in('ex','bx','dx','r','opt','pv','calc') if k in d}))
CB={c['id']:c for c in CARDS}
OPEN=[c for c in CARDS if c['st']!='stop']
incat=lambda k:[c for c in CARDS if k in c['cats']]
PAIRS=[('shinhan-mrlife','lotte-loca-likit20'),('shinhan-discount-plan','lotte-loca-likit20'),('kb-cheongchun-toktok','samsung-id-simple'),('hyundai-zwork-edition2','kb-wesh-all')]
CALC=json.loads(subprocess.run(['node',str(B/'calc.js')],input=json.dumps(dict(cards=CARDS,prof=PROF,pairs=PAIRS)),capture_output=True,text=True,check=True).stdout)
# ---------- 참고 자료 ----------
S={k:CB[v]['src'][0] for k,v in dict(mrlife='shinhan-mrlife',selup='samsung-id-select-up',toktok='kb-cheongchun-toktok',bbig='shinhan-bbig',zero3='hyundai-zero3-discount',simple='samsung-id-simple',likit2='lotte-loca-likit20',plan='shinhan-discount-plan',deepoil='shinhan-deepoil',goodday='kb-goodday',digital='samsung-taptap-digital',selon='samsung-id-select-on',tapo='samsung-taptapO',d4='woori-cardui-jeongseok2',zwork='hyundai-zwork-edition2',hm='hyundai-m',ddream='shinhan-deepdream',toss12='lotte-loca-likit12').items()}
S['global']=CB['samsung-idglobal']['src'][0]
EL='https://www.easylaw.go.kr/CSP/CnpClsMain.laf?csmSeq=585&ccfNo=4&cnpClsNo=1&cciNo='
S.update(wooriq=('우리카드 카드 발급 기준','https://m.wooricard.com/dcmw/yh1/crd/crd13/cardisuinqcan/M1CRD213S13.do'),loss=('법제처 생활법령, 신용카드 분실·도난',EL+'1'),refund=('법제처 생활법령, 카드 해지와 연회비 반환',EL+'2'),
 hometax=('국세청 홈택스','https://www.hometax.go.kr/'),kbtax=('KB의 생각, 신용카드와 체크카드 소득공제','https://kbthink.com/year-end-tax/creditcard.html'),kpass=('모두의카드(K-패스) 공식 누리집','https://korea-pass.kr/'),
 dcc=('매일신문, 해외 원화결제 수수료 보도(2026.9.27)','https://www.imaeil.com/page/view/2026092709065100104'),point=('여신금융협회 카드포인트 통합조회','https://gongsi.crefia.or.kr/portal/financialConInfo/cardPoint'))
# ---------- 글 읽기 ----------
def inline(t,P=''):
    t=html.escape(t,quote=False);t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    return re.sub(r'\[(.+?)\]\((.+?)\)',lambda m:f'<a href="{m[2] if m[2].startswith("http") else P+m[2]}">{m[1]}</a>',t)
def table(rows,num=0,P=''):
    h,*b=rows;c=lambda i:' class="n"' if num and i>=len(h)-num else ''
    return '<div class="tw"><table><thead><tr>'+''.join(f'<th scope="col"{c(i)}>{inline(x,P)}</th>' for i,x in enumerate(h))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td{c(i)}>{inline(x,P)}</td>' for i,x in enumerate(r))+'</tr>' for r in b)+'</tbody></table></div>'
def md(lines,blocks,P):
    o=[];faq=[];src=[];i=0
    while i<len(lines):
        l=lines[i];grp=None
        for pat,tag in((r'- ','ul'),(r'\d+\. ','ol'),(r'\|','t')):
            if re.match(pat,l):
                grp=[]
                while i<len(lines) and re.match(pat,lines[i]):grp.append(re.sub('^'+pat,'',lines[i]));i+=1
                o.append(table([x.split('|') for x in grp],0,P) if tag=='t' else f'<{tag}>'+''.join(f'<li>{inline(x,P)}</li>' for x in grp)+f'</{tag}>');break
        if grp:continue
        if l.startswith('%'):o.append(blocks[l.strip('%')](P))
        elif l.startswith('## '):o.append(f'<h2>{inline(l[3:],P)}</h2>')
        elif l.startswith('> '):o.append(f'<p class="note">{inline(l[2:],P)}</p>')
        elif l.startswith('? '):faq.append(l[2:].split('|',1))
        elif l.startswith('SRC'):src=l[4:].split(',')
        elif l.strip():o.append(f'<p>{inline(l,P)}</p>')
        i+=1
    return '\n'.join(o),faq,src
def gloss(h):
    """본문 문단에서 용어가 처음 나올 때만 풀이 버튼을 붙입니다."""
    done=set();skip=0;out=[]
    for p in re.split(r'(<[^>]+>)',h):
        if p.startswith('<'):
            if re.match(r'<(a|h\d|button|th|summary|select|label)\b',p):skip+=1
            elif re.match(r'</(a|h\d|button|th|summary|select|label)>',p):skip-=1
        elif not skip and p.strip():
            for t,_ in sorted(GL,key=lambda x:-len(x[0])):
                if t not in done and t in p and t!='본전':
                    p=p.replace(t,f'<button type="button" class="gl" data-t="{t}">{t}</button>',1);done.add(t);break
        out.append(p)
    return ''.join(out)
faqhtml=lambda f,P='':'<h2>자주 묻는 질문</h2>'+''.join(f'<details><summary>{esc(q)}</summary><p>{inline(a,P)}</p></details>' for q,a in f) if f else ''
srchtml=lambda s:'<section class="src"><h2>참고한 자료</h2><ul>'+''.join(f'<li><a href="{esc(u)}" rel="noopener">{esc(n)}</a></li>' for n,u in s)+f'</ul><p>{DATEK}에 확인했습니다.</p></section>'
def rank(k):
    def f(P):
        L=[c for c in OPEN if CALC['cards'][c['id']][k]];key=lambda c:-CALC['cards'][c['id']][k]['net'];o=''
        for t,s in(('무실적 카드',[c for c in L if c['nomin']]),('특화 카드',[c for c in L if not c['nomin']])):
            o+=f'<h3>{t} 상위 4종</h3>'+table([['카드','월 최대 할인','연회비','연 순이익']]+[[f"[{c['iss']} {c['n']}](card/{c['id']}/index.html)"+(' (발급 확인 필요)' if c['st']=='check' else ''),won(CALC['cards'][c['id']][k]['month']),feek(c['fee']),won(CALC['cards'][c['id']][k]['net'])] for c in sorted(s,key=key)[:4]],3,P)
        return o
    return f
def baser(c):return next(r['r'] for r in c['r'] if r.get('base'))
def evennomin(P):
    L=sorted([c for c in OPEN if c['nomin']],key=lambda c:c['fee']/baser(c))
    return table([['카드','기본 할인·적립','연회비(가장 싼 것)','본전이 되는 한 달 이용액']]+[[f"[{c['iss']} {c['n']}](card/{c['id']}/index.html)",f'{baser(c)}%',feek(c['fee']),f"약 {c['fee']/12/baser(c)*100/10000:.1f}만원"] for c in L],2,P)
def pairs(P):
    return table([['메인 카드','서브 카드','메인 한 장만','두 장 나눠 쓰기','차이']]+[[CB[a]['n'],CB[b]['n'],won(r['one']),won(r['net']),(won(r['net']-r['one']) if r['net']>r['one'] else '한 장이 유리')] for (a,b),r in zip(PAIRS,CALC['pairs'])],3,P)+'<p class="small">연회비를 뺀 한 해 예상 금액입니다. 금액은 최대 예상치입니다.</p>'
BLK=dict(rank30=rank(0),rank50=rank(1),rank100=rank(2),evennomin=evennomin,pairs=pairs)
# ---------- 껍데기 ----------
ST=B/'static';JS=['site.js','home.js','find.js','compare.js','my.js','engine.js']
VER=hashlib.md5(b''.join((ST/f).read_bytes() for f in JS+['style.css'])+(B/'data.py').read_bytes()+rd('gloss.txt').encode()).hexdigest()[:8]
MENU=[('index.html','카드 비교'),('find.html','내 카드 찾기'),('compare.html','비교함'),('my.html','내 카드'),('guide/index.html','안내 글'),('about.html','소개')]
TABS=[('index.html','홈','<path d="M3 11 12 4l9 7v9H3z"/>'),('find.html','찾기','<circle cx="11" cy="11" r="7"/><path d="m16 16 5 5"/>'),('compare.html','비교','<path d="M4 5h7v14H4zM13 5h7v14h-7z"/>'),('my.html','내 카드','<path d="M3 6h18v12H3zM3 10h18"/>'),('guide/index.html','안내','<path d="M5 3h14v18H5zM8 8h8M8 12h8M8 16h5"/>')]
FOOT=[('issuer/index.html','카드사별 카드'),('vs/index.html','카드 맞대결'),('check-cards.html','체크카드'),('exclusions.html','실적 제외 비교'),('overseas-cost.html','해외 결제 총비용'),('checklist.html','발급 전 체크리스트'),('glossary.html','용어 풀이'),('changes.html','변경 기록'),('method.html','평가 기준'),('about.html','소개'),('contact.html','문의'),('privacy.html','개인정보처리방침'),('terms.html','이용약관')]
PAGES=[]
def page(path,title,desc,body,crumb=(),index=True,ads=False,scripts=(),faq=None,schema=None,attr='',art=False):
    P='../'*path.count('/');clean=re.sub(r'index\.html$','',path);u=URL+clean;t=title
    ld=list(schema or [])
    if art:ld.append({"@context":"https://schema.org","@type":"Article","headline":art,"description":desc,"datePublished":DATE,"dateModified":DATE,"inLanguage":"ko-KR","author":{"@type":"Organization","name":NAME,"url":URL},"publisher":{"@type":"Organization","name":NAME,"url":URL},"image":URL+"assets/img/og-image.png","mainEntityOfPage":u})
    if crumb:ld.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":URL+re.sub(r'index\.html$','',x)} for i,(n,x) in enumerate([('홈','')]+list(crumb))]})
    if faq:ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub(r'\[(.+?)\]\(.+?\)',r'\1',a)}} for q,a in faq]})
    cr='<nav class="crumb" aria-label="현재 위치"><a href="'+P+'index.html">홈</a>'+''.join(' › '+(f'<a href="{P}{x}">{esc(n)}</a>' if i<len(crumb)-1 else esc(n)) for i,(n,x) in enumerate(crumb))+'</nav>' if crumb else ''
    cur=lambda x:' aria-current="page"' if x==path or (x.startswith('guide/') and path.startswith('guide/')) else ''
    h=f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{esc(desc)}">
{f'<link rel="canonical" href="{u}">' if index else ''}
<meta name="naver-site-verification" content="{NAVER}" />
<meta name="google-adsense-account" content="{PUB}">
<meta name="robots" content="{'index,follow,max-image-preview:large' if index else 'noindex,follow'}">
<script>try{{var d=document.documentElement,s=localStorage;d.dataset.theme=s.getItem('cardgyeol.theme')||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');if(s.getItem('cardgyeol.big'))d.dataset.big=1}}catch(e){{}}</script>
<link rel="stylesheet" href="{P}assets/fonts/fonts.css?v={VER}">
<link rel="stylesheet" href="{P}assets/css/style.css?v={VER}">
<link rel="icon" type="image/svg+xml" href="{P}assets/img/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="{P}assets/img/favicon-48.png">
<link rel="apple-touch-icon" href="{P}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{P}manifest.webmanifest">
<meta name="theme-color" content="#14171F">
<meta property="og:type" content="{'article' if art else 'website'}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{URL}assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
{''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False).replace('</','<\\/')+'</script>' for x in ld)}
</head>
<body data-root="{P}"{' data-ads' if ads else ''}{attr}>
<a class="skip" href="#content">본문으로 건너뛰기</a>
<header class="site"><div class="wrap bar"><a class="brand" href="{P}index.html">{NAME}</a>
<nav class="menu" aria-label="메뉴">{''.join(f'<a href="{P}{x}"{cur(x)}>{n}</a>' for x,n in MENU)}</nav>
<div class="tools"><button type="button" id="bigBtn" aria-label="큰 글씨" aria-pressed="false">가<b>가</b></button><button type="button" id="themeBtn" aria-label="밝은 화면과 어두운 화면 바꾸기"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/></svg></button></div></div></header>
<main id="content" class="wrap">
{cr}
{body}
</main>
<footer><div class="wrap"><nav class="fl" aria-label="사이트 정보">{''.join(f'<a href="{P}{x}">{n}</a>' for x,n in FOOT)}</nav>
<p>카드결은 신용카드 상품을 광고·중개·판매하지 않는 정보성 사이트입니다. 조건은 수시로 바뀌니 신청 전에 카드사 공식 페이지에서 확인하세요. 마지막 확인 {DATEK}</p></div></footer>
<nav class="tabbar" aria-label="빠른 메뉴">{''.join(f'<a href="{P}{x}"{cur(x)}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">{i}</svg>{n}</a>' for x,n,i in TABS)}</nav>
<script src="{P}assets/js/data.js?v={VER}" defer></script>
<script src="{P}assets/js/site.js?v={VER}" defer></script>
{''.join(f'<script src="{P}assets/js/{s}?v={VER}" defer></script>' for s in scripts)}
</body>
</html>
'''
    if path=='404.html':h=re.sub(r'(href|src)="(?!/|http|#)',r'\1="/',h).replace('data-root=""','data-root="/"')
    f=ROOT/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(re.sub(r'\n{2,}','\n',h))
    if index:PAGES.append((clean,re.sub('<.*?>','',t),desc))
# ---------- 카드 조각 ----------
stb=lambda c:f'<span class="bd {c["st"]}">{STAT[c["st"]]}</span>' if c['st']!='on' else ''
needt=lambda c:'없음' if not c['T'] else '기본 할인은 없음' if c['nomin'] else feek(c['T'][0])
def netk(c):
    q=CALC['cards'][c['id']][1];return '계산 불가' if not q else '최대 '+won(q['net']) if q['net']>=0 else '손해 '+won(-q['net'])+' (실적 부족)' if c['T'] and not q['tier'] else '손해 '+won(-q['net'])
def tile(c,P=''):
    kw=' '.join([c['iss'],c['n'],c['tag']]+[r[0]+' '+r[1] for r in c['rows']]+[CATN[k] for k in c['cats']])
    return f'''<li class="tile" style="--ic:{c['col']}" data-kw="{esc(kw)}" data-cats="{' '.join(c['cats'])}" data-fee="{c['fee']}" data-min="{0 if c['nomin'] or not c['T'] else c['T'][0]}" data-date="{DATE}" data-st="{c['st']}"><div class="top"><div class="iss">{c['iss']}</div><h3><a href="{P}card/{c['id']}/index.html">{esc(c['n'])}</a></h3></div><div class="in"><div class="tag">{c['tag']}</div>{stb(c)}<p>{esc(c['rows'][0][0])}: {esc(c['rows'][0][1])}</p><dl class="kv"><div><dt>연회비</dt><dd>{feek(c['fee'])}부터</dd></div><div><dt>전월 실적</dt><dd>{needt(c)}</dd></div><div class="w"><dt>월 50만원 쓸 때 연 순이익</dt><dd>{netk(c)}</dd></div></dl></div><div class="act"><button type="button" class="btn" data-cmp="{c['id']}">비교 담기</button><button type="button" class="btn" data-save="{c['id']}">찜</button></div></li>'''
tiles=lambda L,P='',i='':f'<ul class="cards"{i}>'+''.join(tile(c,P) for c in L)+'</ul>'
glist=lambda L,P='':'<ul class="glist">'+''.join(f'<li><a href="{P}{u}">'+(f'<span class="bd">{b}</span>' if b else '')+f'<b>{esc(t)}</b><span>{esc(d)}</span></a></li>' for u,t,d,b in L)+'</ul>'
# ---------- 안내 글 ----------
G=[];cur=None
for l in rd('guides.txt').splitlines():
    if l.startswith('@'):
        s,t,d,k=l[1:].split('|');cur=dict(s=s,t=t,d=d,k=k,L=[]);G.append(cur)
    elif l:cur['L'].append(l)
GI=[(f"guide/{g['s']}.html",g['t'],g['d'],g['k']) for g in G]
for n,g in enumerate(G):
    b,faq,src=md(g['L'],BLK,'../');nx=[GI[(n+1)%len(G)],GI[(n+5)%len(G)]]
    page(f"guide/{g['s']}.html",f"{g['t']} — {NAME}",g['d'],f'<article class="art"><h1>{esc(g["t"])}</h1><p class="small">{DATEK} 작성, 카드결</p>{gloss(b)}{faqhtml(faq,"../")}{srchtml([S[x] for x in src])}</article><h2>이어서 읽기</h2>{glist(nx,"../")}',[('안내 글','guide/index.html'),(g['t'],f"guide/{g['s']}.html")],ads=True,faq=faq,art=g['t'])
page('guide/index.html',f'신용카드 안내 글 {len(G)}편 — {NAME}','첫 카드 고르기, 전월 실적, 연회비, 해외 수수료처럼 카드를 쓰면서 자주 막히는 문제를 숫자로 풀었습니다.',f'<h1>신용카드 안내 글</h1><p class="lead">처음이라면 첫 번째 글부터 차례로 읽으세요. 카드를 이미 쓰고 있다면 막히는 주제만 골라 보세요.</p>{glist(GI,"../")}<h2>표와 도구</h2>{glist([("exclusions.html","카드별 실적 제외 비교","교통비, 공과금, 관리비가 실적에 들어가는지 봅니다.",""),("overseas-cost.html","해외 결제 총비용","100만원을 썼을 때 수수료와 할인을 함께 계산합니다.",""),("glossary.html","카드 용어 풀이","어려운 말 30개를 한 줄로 풀었습니다.",""),("checklist.html","발급 전 체크리스트","신청하기 전에 열 가지를 확인합니다.","")],"../")}',[('안내 글','guide/index.html')])
# ---------- 맞대결 ----------
VS=[l[1:].split('|') for l in rd('versus.txt').splitlines() if l]
def vsinfo(v):a,b=CB[v[0]],CB[v[1]];return a,b,f"{a['n']}와 {b['n']} 비교" if False else f"{a['n']} vs {b['n']}"
VI=[]
for a,b,s,w1,w2,pa,pb in VS:
    x,y=CB[a],CB[b];t=f"{x['n']} vs {y['n']}";d=f"{x['iss']} {josa(x['n'].split(' (')[0],'과','와')} {y['iss']} {y['n'].split(' (')[0]}의 연회비, 실적, 소비액별 할인액을 나란히 비교했습니다."
    VI.append((f'vs/{s}.html',t,d,''))
    R=[['항목',x['n'],y['n']],['연회비',feek(x['fee'])+'부터',feek(y['fee'])+'부터'],['처음 필요한 전월 실적',needt(x),needt(y)],['할인받은 금액의 실적 인정',x['dxt'],y['dxt']]]
    for k,p in enumerate(PROF):
        m=[CALC['cards'][i][k] for i in(a,b)];R.append([p[1]+' 쓸 때 연 순이익']+[won(q['net']) if q['net']>=0 else '손해 '+won(-q['net']) for q in m])
    page(f'vs/{s}.html',f'{esc(t)} 비교 — {NAME}',d,f'<div class="art"><h1>{esc(t)}</h1><p class="lead">{w1}</p><div class="two"><div class="box g"><h3>{esc(x["n"])}</h3><p>{pa}</p></div><div class="box g"><h3>{esc(y["n"])}</h3><p>{pb}</p></div></div><h2>숫자로 비교</h2>{table(R)}<p class="small">최대 예상치입니다. <a href="../method.html">계산 방법</a>에 소비 비율을 공개했습니다.</p><h2>차이가 나는 이유</h2>{gloss("<p>"+w2+"</p>")}<h2>{esc(x["n"])} 피해야 할 사람</h2><p>{x["lose"]}</p><h2>{esc(y["n"])} 피해야 할 사람</h2><p>{y["lose"]}</p>{srchtml([x["src"][0],y["src"][0]])}</div><h2>카드 자세히 보기</h2>{tiles([x,y],"../")}',[('카드 맞대결','vs/index.html'),(t,f'vs/{s}.html')],ads=True,art=t)
page('vs/index.html',f'카드 맞대결 {len(VS)}가지 — {NAME}','둘 중 하나를 고민하는 카드끼리 연회비와 할인액, 맞는 사람을 비교했습니다.',f'<h1>카드 맞대결</h1><p class="lead">이름이나 혜택이 비슷해 헷갈리는 카드 두 장을 짝지었습니다. 다른 조합은 비교함에서 직접 고르세요.</p>{glist(VI,"../")}<div class="row"><a class="btn p" href="../compare.html">직접 골라 비교하기</a></div>',[('카드 맞대결','vs/index.html')])
# ---------- 카드 상세 ----------
CH=[l.split('|') for l in rd('changes.txt').splitlines() if l]
for c in CARDS:
    P='../../';i=c['id'];full=f"{c['iss']} {c['n']}";b=BASE[f'card/{i}/index.html'];r=CALC['cards'][i]
    warn=''
    if c['st']=='stop':warn=f'<div class="box w"><h3>{c["stop"]}에 새 발급이 끝난 카드입니다</h3><p>지금은 신청할 수 없습니다. 아래 카드를 대신 살펴보세요.</p><div class="row">'+''.join(f'<a class="chip" href="{P}card/{a}/index.html">{esc(CB[a]["iss"]+" "+CB[a]["n"])}</a>' for a in c['alt'])+'</div></div>'
    elif c['st']=='check':warn='<div class="box g"><h3>지금 발급되는지 먼저 확인하세요</h3><p>카드사 공식 화면에서 발급 가능 여부를 확인하지 못했습니다. 카드사 앱에서 상품이 검색되는지 보고 결정하세요.</p></div>'
    ap='' if c['st']=='stop' else f'<a class="btn p" href="{esc(c["apply"])}" rel="noopener nofollow" target="_blank">{ {None:"카드사 상품 안내 보기",1:"카드사 홈페이지로 가기",2:"카드사 목록에서 찾기"}[c["ah"]]}</a>'
    if r[0]:
        ct=table([['한 달 이용액','월 최대 할인','한 해 할인','연회비 뺀 금액']]+[[p[1],won(q['month']),won(q['year']),won(q['net']) if q['net']>=0 else '손해 '+won(-q['net'])] for p,q in zip(PROF,r)],3)
        miss=[p[1] for p,q in zip(PROF,r) if c['T'] and q['tier']==0]
        ct+=f'<p>{", ".join(miss)}을 쓰는 경우에는 실적에서 빠지는 금액 때문에 첫 조건 {feek(c["T"][0])}을 채우지 못합니다.</p>' if miss else ''
        top=max(r[1]['by'].items(),key=lambda x:x[1]) if r[1]['by'] else None
        ct+=f'<p>월 50만원을 쓸 때 할인이 가장 많이 나오는 곳은 {CN[top[0]]}이고 {won(top[1])}입니다.</p>' if top and top[0]!='etc' and not c['nomin'] and r[1]['tier'] else ''
        ct+=f'<p class="small">{c["skip"] or ""} 할인 브랜드를 모두 맞췄을 때의 최대 예상치입니다. <a href="{P}method.html">계산 방법</a></p>'
    else:ct='<p class="note">영역별 한도를 확인하지 못해 계산하지 않았습니다. 짐작한 숫자는 싣지 않습니다.</p>'
    ch=[x for x in CH if x[3]==i or (i=='hana-travlog' and x[3]=='samsung-idglobal') or (i in('shinhan-cheoum','nh-correct-flex','ibk-hi') and x[3]=='bc-baro-clear-plus')]
    vs=[v for v,q in zip(VI,VS) if i in q[:2]]
    sim=[x for x in OPEN if x['id']!=i and set(x['cats'])&set(c['cats']) and (x['ik']!=c['ik'])]
    sim=sorted(sim,key=lambda x:(-len(set(x['cats'])&set(c['cats'])),abs(x['fee']-c['fee'])))[:3]
    body=f'''<div class="hero"><div class="visual" style="--ic:{c['col']}"><span class="iss">{c['iss']}</span><b>{esc(c['n'])}</b></div><div><h1>{b[1]}</h1><p class="tag">{c['tag']}</p><p>{stb(c)} <span class="bd {c['g']}">{c['gt']}</span> <span class="small">{GRADE[c['g']][1]}</span></p><dl class="facts"><div><dt>연회비</dt><dd>{feek(c['fee'])}부터</dd></div><div><dt>전월 실적</dt><dd>{needt(c)}</dd></div><div><dt>국제 브랜드</dt><dd>{c['brand']}</dd></div></dl><div class="row">{ap}<button type="button" class="btn" data-cmp="{i}">비교 담기</button><button type="button" class="btn" data-save="{i}">찜</button><button type="button" class="btn" data-mine="{i}">내 카드에 추가</button></div></div></div>
{warn}<div class="art"><h2>카드결 해설</h2>{gloss('<p class="lead">'+c['note']+'</p>')}</div>
<div class="two"><div class="box g"><h3>이런 사람에게 맞습니다</h3><p>{c['win']}</p></div><div class="box w"><h3>이런 사람은 피하세요</h3><p>{c['lose']}</p></div></div>
<h2>혜택과 월 한도</h2>{table([['쓰는 곳','혜택','월 한도']]+c['rows'])}<p class="small">{'한도가 여러 개면 전월 실적 '+', '.join(feek(t) for t in c['T'])+' 이상 순서입니다.' if len(c['T'])>1 else ''}</p>
<h2>얼마를 돌려받을까</h2>{ct}<div class="row"><a class="btn" href="{P}find.html">내 소비로 계산하기</a></div>
<h2>실적에서 빠지는 것</h2><p>{c['exc'] or '공식 목록을 확인하지 못했습니다. 상품설명서에서 확인하세요.'}</p><p><b>할인받은 금액의 실적 인정:</b> {c['dxt']}</p>
<h2>연회비</h2>{table([['종류','연회비']]+[[n,won(f)] for n,f in c['fees']],1)}
{'<h2>맞대결</h2>'+glist(vs,P) if vs else ''}
<h2>함께 볼 카드</h2>{tiles(sim,P)}
<h2>신청하기 전에</h2><p><a href="{P}checklist.html">발급 전 체크리스트 10가지</a>를 먼저 확인하세요.</p>
{'<h2>이 카드의 변경 기록</h2><ul>'+''.join(f'<li>{x[0]}: {x[2]}</li>' for x in ch)+'</ul>' if ch else ''}{srchtml(c['src'])}'''
    ds=f"{full}: {c['tag']}. 연회비 {feek(c['fee'])}부터, 전월 실적 {needt(c)}. 혜택별 월 한도와 소비액별 예상 할인액, 피해야 할 사람까지 정리했습니다."
    page(f'card/{i}/index.html',b[0],ds,body,[(CATN[c['cats'][0]]+' 카드',f"category/{c['cats'][0]}/index.html"),(c['n'],f'card/{i}/index.html')],ads=True,attr=f' data-card="{i}"',art=full)
# ---------- 분류·카드사 ----------
for l in rd('cats.txt').splitlines():
    if not l:continue
    k,a,b2,nx=l.split('|');L=incat(k);b=BASE[f'category/{k}/index.html'];fix=lambda s:re.sub(r'\d+종',f'{len(L)}종',s)
    link={'twenties':('check-cards.html','체크카드 모음'),'new':('changes.html','변경 기록'),'no-min':('guide/no-min-or-perk.html','무실적과 특화 비교'),'lifestyle':('find.html','내 카드 찾기'),'fuel':('guide/fuel-card.html','주유 카드 비교법'),'transit':('guide/transit-card.html','교통비 줄이기'),'overseas':('overseas-cost.html','해외 결제 총비용')}[k]
    R=[['카드','연회비','전월 실적','월 50만원 쓸 때 연 순이익']]
    for c in sorted(L,key=lambda c:-(CALC['cards'][c['id']][1] or {'net':-1e9})['net']):
        q=CALC['cards'][c['id']][1];R.append([f"[{c['iss']} {c['n']}](card/{c['id']}/index.html)"+(' (발급 중단)' if c['st']=='stop' else ''),feek(c['fee']),needt(c),'계산 불가' if not q else won(q['net']) if q['net']>=0 else '손해 '+won(-q['net'])])
    page(f'category/{k}/index.html',fix(b[0]),f"{a.split('. ')[0].rstrip('.')}. {len(L)}종의 연회비와 전월 실적, 예상 순이익을 비교했습니다.",f'<h1>{fix(b[1])}</h1><p class="lead">{a}</p>{tiles(L,"../../")}<h2>월 50만원을 쓸 때 순서</h2>{table(R,1,"../../")}<p class="small">최대 예상치입니다. 순서는 소비에 따라 달라집니다.</p><div class="art"><h2>고를 때 볼 점</h2>{gloss("<p>"+b2+"</p>")}<p>{nx} <a href="../../{link[0]}">{link[1]} 보기</a></p></div><h2>다른 분류</h2><div class="chips">{"".join(f"""<a class="chip" href="../{z}/index.html">{n}</a>""" for z,n in CATN.items() if z!=k)}</div>',[(CATN[k]+' 카드',f'category/{k}/index.html')],ads=True)
IT=dict(l.split('|',1) for l in rd('issuers.txt').splitlines() if l)
for k,t in IT.items():
    L=[c for c in CARDS if c['ik']==k];n=ISS[k][0]
    page(f'issuer/{k}/index.html',f'{n} {len(L)}종 비교 — {NAME}',f'카드결이 정리한 {n} {len(L)}종의 연회비, 전월 실적, 대표 혜택과 고르는 기준입니다.',f'<h1>{n} {len(L)}종 비교</h1><p class="lead">{t}</p>{tiles(L,"../../")}',[('카드사별 카드','issuer/index.html'),(n,f'issuer/{k}/index.html')])
oth=[k for k in ISS if k not in IT]
page('issuer/index.html',f'카드사별 카드 모아보기 — {NAME}','카드사 10곳의 카드를 모아 보고 카드사마다 다른 특징을 비교합니다.',f'<h1>카드사별 카드</h1><p class="lead">같은 카드사 안에서 고르면 앱 하나로 관리할 수 있습니다.</p>{glist([(f"issuer/{k}/index.html",ISS[k][0]+" "+str(sum(c["ik"]==k for c in CARDS))+"종",IT[k].split(". ")[0]+".","") for k in IT],"../")}'+''.join(f'<h2>{ISS[k][0]}</h2>{tiles([c for c in CARDS if c["ik"]==k],"../")}' for k in oth),[('카드사별 카드','issuer/index.html')])
# ---------- 표 페이지 ----------
def exv(c,ws):return '실적 조건 없음' if not c['T'] else '미확인' if not c['exc'] else '빠짐' if any(w in c['exc'] for w in ws) else '제외 목록에 없음'
X=[['카드','대중교통','공과금','아파트 관리비','할인받은 금액']]+[[f"[{c['n']}](card/{c['id']}/index.html)",exv(c,['대중교통']),'빠짐' if c['id']=='shinhan-discount-plan' else exv(c,['공과금']),'인정' if c['id']=='samsung-id-select-up' else exv(c,['관리비']),c['dxt']] for c in CARDS if c['T']]
page('exclusions.html',f'카드별 실적 제외 항목 비교 — {NAME}','교통비, 공과금, 관리비, 할인받은 금액이 전월 실적에 들어가는지 카드별로 비교한 표입니다.',f'<h1>카드별 실적 제외 항목 비교</h1><p class="lead">같은 30만원을 써도 어떤 카드는 실적이 되고 어떤 카드는 안 됩니다. 실적 조건이 있는 카드만 모았습니다.</p>{gloss(table(X))}<div class="art"><h2>표 읽는 법</h2><p><b>제외 목록에 없음</b>은 확인한 안내의 제외 항목에 그 이름이 없다는 뜻입니다. 실적으로 인정한다고 카드사가 약속한 것은 아니니, 큰 금액을 넣기 전에 앱에서 한 번 확인하세요.</p><p><b>할인받은 금액이 빠짐</b>은 1만원을 결제해 1천원을 할인받으면 1만원 전부가 실적에서 빠진다는 뜻입니다. 이런 카드는 할인받지 않는 소비로 실적을 따로 채워야 합니다.</p><p>세금, 4대보험, 상품권, 선불카드 충전, 현금서비스는 거의 모든 카드에서 빠집니다. <a href="guide/min-spend.html">전월 실적을 자세히 설명한 글</a>도 함께 보세요.</p></div>',[('실적 제외 비교','exclusions.html')],ads=True)
AB=sorted([c for c in OPEN if CALC['abroad'].get(c['id']) and c['id'] not in('hana-travlog','shinhan-discount-plan','hyundai-m') and '해외' in str(c['rows']) or c['id'] in('samsung-id-simple','woori-every-discount','hyundai-zero-up','hyundai-zero3-discount')],key=lambda c:-(CALC['abroad'][c['id']]-(0 if c['id']=='samsung-idglobal' else 12000)))
AR=[['카드','할인·적립','수수료','실제로 남는 돈']]
for c in AB:
    a=CALC['abroad'][c['id']];f=0 if c['id']=='samsung-idglobal' else 12000;AR.append([f"[{c['iss']} {c['n']}](card/{c['id']}/index.html)",won(a),'면제' if not f else won(f),won(a-f) if a>=f else won(f-a)+' 더 냄'])
AR+=[['신한카드 SOL트래블 체크','0원','면제','0원'],['[하나카드 트래블로그 신용카드](card/hana-travlog/index.html)','30,000원','미확인','미확인']]
page('overseas-cost.html',f'해외 결제 총비용 비교 — {NAME}','해외에서 100만원을 결제할 때 수수료와 할인을 함께 계산해 실제로 남는 돈을 카드별로 비교했습니다.',f'<h1>해외에서 100만원을 쓰면 얼마가 남을까</h1><p class="lead">할인에서 수수료를 뺀 금액입니다. 할인율이 같아도 수수료를 면제하는 카드가 앞섭니다.</p>{table(AR,3)}<div class="art"><h2>계산에 쓴 값</h2><ul><li>수수료는 브랜드 1.0%와 해외이용 0.2%를 더해 1.2%로 보았습니다. 브랜드와 카드사에 따라 다를 수 있습니다.</li><li>전월 실적 없이 받는 할인만 넣었습니다. 한 번에 10만원 미만으로 나눠 결제한 것으로 보았습니다.</li><li>연회비와 환율 차이는 넣지 않았습니다.</li><li>Discount Plan과 현대카드 M처럼 실적을 채워야 해외 할인이 커지는 카드는 뺐습니다.</li></ul><h2>표보다 더 중요한 한 가지</h2><p>매장에서 원화 결제를 고르면 3~8%, 100만원에 3만~8만원이 더 붙습니다. 어떤 카드의 할인도 이 금액을 메우지 못합니다. <a href="guide/overseas-payment.html">원화결제 막는 방법</a>을 출국 전에 확인하세요.</p></div>{srchtml([S["global"],S["dcc"],("신한카드 SOL트래블 체크 상품 안내",SH+"apply/check/1225714_2206.html")])}',[('해외 결제 총비용','overseas-cost.html')],ads=True)
KBC='https://m.kbcard.com/CRD/DVIEW/MCAMCXHIACRC0002?mainCC=b&allianceCode='
page('check-cards.html',f'연회비 없는 체크카드 3종 — {NAME}','신용카드가 부담스러운 사람을 위해 연회비 없는 체크카드 3종의 조건과 혜택을 정리했습니다.',f'''<h1>연회비 없는 체크카드 3종</h1><p class="lead">체크카드는 통장에 있는 돈만큼만 쓰고 신용 심사가 가볍습니다. 첫 카드로 쓰거나 신용카드와 함께 쓰기 좋습니다.</p>
{table([['카드','맞는 사람','전월 실적','대표 혜택'],['KB Youth Club 체크카드','만 18~29세','20만원','묶음 두 가지 가운데 하나를 골라 OTT 50% 또는 쇼핑 멤버십 50% 할인'],['노리2 체크카드 (KB Pay)','여러 곳에서 조금씩 쓰는 사람','20만원부터, 커피는 없음','커피 10%(월 3천원), 통합 월 한도 2만~5만원'],['SOL트래블 체크카드','해외여행을 가는 사람','30만원 (해외 혜택은 별도)','해외 결제 수수료와 ATM 수수료 면제, 편의점 5%·교통 1% 각각 월 3천원']])}
<div class="art"><h2>KB Youth Club 체크카드</h2><p>서른이 되기 전에만 만들 수 있습니다. A 묶음은 OTT 50%, 앱 30%, 여가·교통·편의점 20%이고 B 묶음은 멤버십 50%, 통신 30%, 패션·배달·편의점 20%입니다. 구독이 많으면 A, 쇼핑과 배달이 많으면 B가 맞습니다. 묶음별 세부 한도는 상품 안내에서 확인하세요.</p>
<h2>노리2 체크카드 (KB Pay)</h2><p>나이 제한 없이 고를 수 있습니다. 전월 20만원, 40만원, 60만원, 80만원에 따라 한 달 통합 한도가 2만원, 3만원, 4만원, 5만원으로 올라갑니다. 커피 10%는 실적이 없어도 됩니다.</p>
<h2>SOL트래블 체크카드</h2><p>해외에서 붙는 브랜드 수수료와 해외이용 수수료를 받지 않습니다. 미리 환전해 두고 쓰는 방식이라 환율이 내렸을 때 바꿔 둘 수 있습니다. 공항 라운지는 반년에 한 번이고 이용 조건이 따로 있습니다.</p>
<h2>신용카드로 넘어갈 때</h2><p>한 달 카드 지출이 30만원을 꾸준히 넘고 소득이 있다면 신용카드의 할인이 더 커지기 시작합니다. <a href="guide/first-card.html">첫 신용카드 고르는 순서</a>를 보세요. 연말정산까지 생각한다면 <a href="guide/credit-or-check.html">두 카드를 나눠 쓰는 법</a>이 도움이 됩니다.</p></div>{srchtml([("KB국민카드 Youth Club 체크카드",KBC+"04124"),("KB국민카드 노리2 체크카드 (KB Pay)",KBC+"07964"),("신한카드 SOL트래블 체크카드",SH+"apply/check/1225714_2206.html")])}''',[('체크카드','check-cards.html')],ads=True)
page('glossary.html',f'신용카드 용어 풀이 {len(GL)}개 — {NAME}','전월 실적, 통합 한도, 청구 할인처럼 카드 설명서에 자주 나오는 말을 한 줄로 풀었습니다.',f'<div class="art"><h1>신용카드 용어 풀이</h1><p class="lead">다른 페이지에서도 점선이 그어진 말을 누르면 뜻이 바로 나옵니다.</p><dl>'+''.join(f'<dt><b>{t}</b></dt><dd style="margin:0 0 16px">{d}</dd>' for t,d in sorted(GL))+'</dl></div>',[('용어 풀이','glossary.html')],ads=True)
page('changes.html',f'카드 정보 변경 기록 — {NAME}','카드 혜택과 발급 상태가 바뀔 때마다 무엇을 고쳤는지 날짜와 함께 남깁니다.','<h1>카드 정보 변경 기록</h1><p class="lead">틀린 정보를 고친 것도 숨기지 않고 적습니다.</p>'+table([['날짜','카드','고친 내용']]+[[x[0],f'[{x[1]}](card/{x[3]}/index.html)' if x[3] else x[1],x[2]] for x in CH]),[('변경 기록','changes.html')])
PR=[['쓰는 곳']+[p[1] for p in PROF]]+[[n]+[won(p[2].get(k,0)) if p[2].get(k) else '없음' for p in PROF] for k,n,_ in CATS if any(p[2].get(k) for p in PROF)]
page('method.html',f'평가 기준과 계산 방법 — {NAME}','예상 할인액을 어떤 소비 비율로 어떻게 계산했는지, 정보의 신뢰 등급을 어떻게 매기는지 공개합니다.',f'''<div class="art"><h1>평가 기준과 계산 방법</h1><p class="lead">순위는 한 해 할인액에서 연회비를 뺀 금액 하나로 정합니다. 카드사가 돈을 내고 순서를 바꿀 수 없습니다.</p>
<h2>정보 신뢰 등급</h2><ul>{''.join(f'<li><b>{a}</b> ({sum(c["g"]==k for c in CARDS)}종): {b}</li>' for k,(a,b) in GRADE.items())}</ul><p>공식 자료로 확인되지 않은 숫자는 짐작하지 않고 미확인으로 적습니다.</p>
<h2>할인액을 계산하는 순서</h2><ol><li>쓴 돈에서 실적에 안 들어가는 항목을 뺍니다.</li><li>할인받은 금액이 실적에서 빠지는 카드는 그 금액도 뺍니다.</li><li>남은 금액으로 열리는 실적 구간을 정합니다. 매달 똑같이 쓴다고 봅니다.</li><li>영역별 할인율을 곱하고 월 한도에서 자릅니다.</li><li>고르는 혜택이 있으면 가장 유리한 것을 고릅니다.</li><li>열두 달을 곱하고 가장 싼 연회비를 뺍니다.</li></ol>
<h2>표에 쓴 소비</h2>{table(PR,3)}<p>카드결이 정한 예시이며 통계 자료가 아닙니다. <a href="find.html">내 소비로 바꿔 계산</a>할 수 있습니다.</p>
<h2>실제보다 크게 나오는 까닭</h2><ul><li>스타벅스 할인 카드는 커피를 모두 스타벅스에서 산 것으로 봅니다. 정유사, 쇼핑몰도 같습니다.</li><li>건당 한도와 할인 횟수는 일부만 반영합니다.</li><li>온라인쇼핑은 모두 할인되는 간편결제로 낸 것으로 봅니다.</li><li>주유는 리터당 1,700원으로, 현대카드 M포인트는 1포인트에 0.67원으로 계산합니다. 둘 다 카드결이 정한 값입니다.</li></ul>
<h2>계산하지 않는 카드</h2><p>월 한도를 확인하지 못한 올바른 FLEX와 hi 카드는 예상 할인액을 싣지 않습니다. 새 발급이 끝난 카드는 추천에서 뺍니다.</p></div>''',[('평가 기준','method.html')])
CK=[('지금 새로 발급되는 카드인가요','카드사 앱에서 상품 이름을 검색합니다.'),('전월 실적을 가장 적게 쓴 달에도 채울 수 있나요','최근 석 달 가운데 가장 적은 달을 봅니다.'),('실적에서 빠지는 항목을 읽었나요','교통비, 관리비, 공과금이 들어 있는지 봅니다.'),('할인받은 금액도 실적에서 빠지나요','빠진다면 다른 소비로 실적을 채워야 합니다.'),('월 한도가 통합인가요, 따로인가요','통합이면 혜택 수가 많아도 받는 돈은 하나입니다.'),('내가 가는 브랜드가 할인 대상인가요','정유사, 카페, 쇼핑몰 이름을 하나씩 맞춰 봅니다.'),('한 해 할인액이 연회비보다 큰가요','<a href="find.html">내 카드 찾기</a>로 계산합니다.'),('해외겸용이 필요한가요','해외에 안 가면 국내전용이 더 쌀 수 있습니다.'),('발급 행사의 유지 조건을 읽었나요','몇 달 안에 해지하면 혜택을 돌려줘야 하는지 봅니다.'),('리볼빙이 함께 신청되지 않았나요','신청서의 선택 동의 항목을 다시 확인합니다.')]
page('checklist.html',f'신용카드 발급 전 체크리스트 10가지 — {NAME}','신용카드를 신청하기 전에 실적, 한도, 발급 상태, 행사 조건을 확인하는 체크리스트입니다.','<div class="art"><h1>발급 전 체크리스트 10가지</h1><p class="lead">카드사 신청 화면을 열기 전에 하나씩 확인하세요. 체크가 여덟 개 아래면 하루 더 생각해 보는 편이 좋습니다.</p>'+''.join(f'<div class="pick"><label style="display:flex;gap:12px;align-items:center;min-height:44px"><input type="checkbox"> {a}</label><p class="small" style="margin:0 0 0 32px">{b}</p></div>' for a,b in CK)+'</div>',[('발급 전 체크리스트','checklist.html')])
# ---------- 도구 ----------
inp=lambda k,n,i:f'<label>{i} {n} <small>만원</small><input type="number" inputmode="decimal" min="0" step="0.1" name="{k}"></label>'
def radios(n,L,t='radio',on=0):return ''.join(f'<label class="opt"><input type="{t}" name="{n}" value="{v}"{" checked" if t=="radio" and i==on else ""}> {x}</label>' for i,(v,x) in enumerate(L))
page('find.html',f'내 소비로 카드 찾기 — {NAME}','질문 5개에 답하거나 한 달 소비를 넣으면 연회비를 빼고 가장 남는 카드를 계산해 드립니다.',f'''<h1>내 소비로 카드 찾기</h1><p class="lead">질문 5개로 빠르게 고르거나, 금액을 직접 넣어 계산하세요. 입력한 내용은 이 기기에만 저장됩니다.</p>
<form id="quiz" class="box"><fieldset><legend>1. 한 달에 카드로 얼마를 쓰나요</legend>{radios('q1',[('20','20만원 안팎'),('30','30만원 안팎'),('50','50만원 안팎'),('100','100만원 이상')],on=1)}</fieldset>
<fieldset><legend>2. 어디에 많이 쓰나요 (3개까지)</legend>{radios('q2',[(k,i+' '+n) for k,n,i in CATS if k in('transit','cafe','conv','food','delivery','online','mart','daiso','telecom','ott','fuel','medical','utility')],'checkbox')}</fieldset>
<fieldset><legend>3. 매달 실적을 챙길 수 있나요</legend>{radios('q3',[('y','챙길 수 있습니다'),('n','신경 쓰기 싫습니다')])}</fieldset>
<fieldset><legend>4. 해외여행이나 직구를 자주 하나요</legend>{radios('q4',[('n','거의 안 합니다'),('y','자주 합니다')])}</fieldset>
<fieldset><legend>5. 연회비는 얼마까지 괜찮나요</legend>{radios('q5',[('10000','1만원까지'),('20000','2만원까지'),('30000','3만원까지')],on=1)}</fieldset><button class="btn p">추천 카드 보기</button></form><div id="quizOut" aria-live="polite"></div>
<h2>금액을 직접 넣어 계산하기</h2><p>한 달 평균을 만원 단위로 적으세요. 예시를 눌러 채운 뒤 고쳐도 됩니다.</p><div class="chips"><button type="button" class="chip" data-prof="0">예시 30만원</button><button type="button" class="chip" data-prof="1">예시 50만원</button><button type="button" class="chip" data-prof="2">예시 100만원</button></div>
<div class="amts" id="amts" style="margin-top:14px">{''.join(inp(*c) for c in CATS)}</div><p id="total" style="font-weight:800" aria-live="polite"></p><label class="opt"><input type="checkbox" id="incCheck"> 발급 여부를 확인하지 못한 카드도 넣기</label><div class="row"><button type="button" class="btn p" id="go">할인액과 본전 계산하기</button></div><div id="out" aria-live="polite"></div>
<h2 id="pair">카드 두 장 조합 계산</h2><p>위에 넣은 소비를 두 카드에 어떻게 나누면 가장 이득인지 찾습니다.</p><div class="row"><label>첫 번째 카드<br><select id="p1"></select></label><label>두 번째 카드<br><select id="p2"></select></label></div><button type="button" class="btn p" id="pairGo">조합 계산하기</button><div id="pairOut" aria-live="polite"></div>
<p class="note">최대 예상치입니다. 할인 브랜드, 시간대, 횟수가 맞지 않으면 줄어듭니다. <a href="method.html">계산 방법 보기</a></p>''',[('내 카드 찾기','find.html')],scripts=['engine.js','find.js'])
b=BASE['compare.html']
page('compare.html',b[0],'신용카드를 최대 세 장까지 골라 연회비, 실적, 소비액별 순이익을 나란히 비교합니다.',f'<h1>{b[1]}</h1><p class="lead">세 장까지 고를 수 있습니다. 고른 카드는 다른 페이지로 가도 남아 있습니다.</p><div class="row" id="pick"></div><div class="row" id="acts" hidden><button type="button" class="btn" id="copy">비교 링크 복사</button><button type="button" class="btn" id="img">이미지로 저장</button></div><input id="link" hidden readonly aria-label="비교 링크" style="width:100%"><div class="tw" id="out" hidden tabindex="0" role="region" aria-label="비교표"></div><div id="empty"><p class="note">위에서 카드를 고르면 비교표가 바로 나옵니다. 무엇을 고를지 모르겠다면 아래 맞대결부터 보세요.</p>{glist(VI)}</div>',[('비교함','compare.html')],scripts=['engine.js','compare.js'],attr=' data-notray="1"')
page('my.html',f'내 카드 — {NAME}','가진 카드의 실적을 확인하고 어디서 어떤 카드를 쓸지 알려 드립니다.','<h1>내 카드</h1><p class="lead">카드 번호는 받지 않습니다. 모든 내용은 이 기기에만 저장됩니다.</p><div class="row"><select id="add" aria-label="추가할 카드"></select><button type="button" class="btn p" id="addBtn">추가</button></div><h2>이번 달 실적</h2><div id="wallet"></div><h2>어디서 어떤 카드를 쓸까</h2><div id="where"></div><h2>찜한 카드</h2><div id="saved"></div><h2>최근 본 카드</h2><div id="recent"></div><div class="row"><button type="button" class="btn" id="wipe">저장한 내용 모두 지우기</button></div>',[('내 카드','my.html')],index=False,scripts=['engine.js','my.js'])
# ---------- 첫 화면 ----------
b=BASE['index.html'];FC=[('twenties','20대 추천'),('no-min','무실적'),('cheap','연회비 1만원 이하'),('lifestyle','생활'),('transit','교통'),('fuel','주유'),('overseas','해외'),('new','최신')]
order=sorted(CARDS,key=lambda c:({'on':0,'check':1,'stop':2}[c['st']],-(CALC['cards'][c['id']][1] or {'net':-1e9})['net']))
page('index.html',b[0],'신용카드 30종의 연회비, 전월 실적, 월 한도를 숫자로 비교합니다. 내 소비를 넣으면 연회비를 빼고 가장 남는 카드를 계산해 드립니다.',f'''<h1>{b[1]}</h1><p class="lead home-lead">신용카드 {len(CARDS)}종을 카드사 자료로 확인하고, 할인액에서 연회비를 뺀 진짜 이득을 계산했습니다.</p>
<div class="quick"><a href="find.html">내 카드 찾기<small>질문 5개로 추천</small></a><a href="guide/first-card.html">첫 카드라면<small>고르는 순서부터</small></a><a href="vs/index.html">카드 맞대결<small>둘 중 뭐가 나을까</small></a><a href="my.html">내 카드<small>실적과 쓸 곳 확인</small></a></div>
<section class="filters" aria-label="카드 고르기"><div class="fbar"><input type="search" id="q" placeholder="카드 이름이나 혜택 검색 (예: 커피, 넷플릭스)" aria-label="카드 검색"><select id="sort" aria-label="정렬"><option value="">순이익 높은 순</option><option value="fee">연회비 낮은 순</option><option value="min">실적 낮은 순</option><option value="date">최근 확인 순</option></select><button type="button" class="btn" id="view">목록으로 보기</button></div><div class="chips">{''.join(f'<button type="button" class="chip" data-cat="{k}" aria-pressed="false">{n}</button>' for k,n in FC)}<button type="button" class="chip" id="hideStop" aria-pressed="false">발급 중단 빼기</button><button type="button" class="chip" id="reset">초기화</button></div></section>
<h2 style="margin-top:0">카드 <span id="count">{len(CARDS)}종</span></h2><p class="small">순이익은 월 50만원을 쓸 때의 최대 예상치입니다. <a href="method.html">계산 방법</a></p>{tiles(order,'',' id="cards"')}<p id="none" class="note" hidden>조건에 맞는 카드가 없습니다. 고른 조건을 하나 빼 보세요.</p>
<h2>먼저 읽을 글</h2>{glist(GI[:4])}<div class="row"><a class="btn" href="guide/index.html">안내 글 모두 보기</a></div>
<h2>분류별로 보기</h2><div class="chips">{''.join(f'<a class="chip" href="category/{k}/index.html">{n} {len(incat(k))}종</a>' for k,n in CATN.items())}</div>
<h2>카드사별로 보기</h2><div class="chips">{''.join(f'<a class="chip" href="issuer/{k}/index.html">{ISS[k][0]}</a>' for k in IT)}<a class="chip" href="issuer/index.html">다른 카드사</a></div>
<h2>최근 변경</h2><ul>{''.join(f'<li>{x[0]} {x[1]}: {x[2]}</li>' for x in CH[:3])}</ul><p><a href="changes.html">변경 기록 모두 보기</a></p>''',ads=True,scripts=['home.js'],schema=[{"@context":"https://schema.org","@type":"WebSite","name":NAME,"url":URL,"inLanguage":"ko-KR"}])
# ---------- 사이트 정보 ----------
gc=lambda k:sum(c['g']==k for c in CARDS)
def info(f,desc,body,index=True):b=BASE[f];page(f,b[0],desc,f'<div class="art"><h1>{b[1]}</h1>{body}</div>',[(b[1],f)] if f!='404.html' else (),index=index)
info('about.html','카드결이 카드 정보를 확인하고 계산하는 방법, 운영 원칙을 소개합니다.',f'''<p class="lead">카드결은 신용카드의 연회비, 전월 실적, 할인 구조를 숫자로 풀어 주는 정보 사이트입니다. 현재 신용카드 {len(CARDS)}종과 체크카드 3종을 싣고 있습니다.</p>
<h2>누가 운영하나요</h2><p>개인이 운영하는 사이트입니다. 카드사나 금융회사 소속이 아니고, 카드를 추천하는 대가로 돈을 받지 않습니다. 운영자는 <a href="contact.html">문의</a>에 적힌 메일로 직접 답합니다.</p>
<h2>정보를 어떻게 확인하나요</h2><p>카드사 상품 안내와 가이드북을 먼저 보고, 공식 자료가 없으면 언론 보도와 비교 자료를 봅니다. {DATEK} 기준으로 공식 확인 {gc('A')}종, 일부 공식 {gc('B')}종, 비교 자료 {gc('C')}종입니다. 등급은 카드마다 표시했습니다. 확인하지 못한 숫자는 미확인으로 남깁니다.</p>
<h2>글은 어떻게 쓰나요</h2><p>자료 정리와 초안 작성에 AI 도구의 도움을 받습니다. 할인액은 <a href="method.html">공개한 계산식</a>으로 구하고, 출처를 각 페이지 아래에 적습니다. 카드를 직접 발급받아 써 본 후기는 아닙니다.</p>
<h2>틀린 내용을 찾았다면</h2><p>카드 이름과 바뀐 내용을 메일로 알려 주세요. 확인해서 고치고 <a href="changes.html">변경 기록</a>에 남깁니다.</p>
<h2>수익은 어떻게 나나요</h2><p>Google AdSense 광고로 운영하거나 운영할 예정입니다. 카드사 링크를 눌러도 카드결이 받는 돈은 없습니다.</p>''')
info('contact.html','카드 정보 오류 제보와 문의를 받는 메일 주소입니다.',f'''<p class="lead"><a href="mailto:{MAIL}">{MAIL}</a></p><p>카드 정보가 틀렸다면 아래 내용을 함께 보내 주세요. 확인이 빨라집니다.</p><ul><li>카드 이름</li><li>틀린 부분과 올바른 내용</li><li>확인할 수 있는 카드사 페이지 주소</li></ul><p class="note">카드 번호, 비밀번호, 주민등록번호는 보내지 마세요. 카드 신청, 심사, 결제 취소는 카드사 고객센터에서만 처리할 수 있습니다.</p>''')
info('privacy.html','카드결의 개인정보 처리, 쿠키와 광고, 기기에 저장되는 정보를 설명합니다.',f'''<p>카드결은 회원가입 없이 이용하는 사이트이며 이름, 연락처, 카드 번호를 받지 않습니다. 이 방침은 {DATEK}부터 적용합니다.</p>
<h2>1. 이 기기에만 저장되는 정보</h2><p>찜한 카드, 최근 본 카드, 비교함, 내 카드 목록, 직접 적은 소비 금액과 실적, 화면 설정은 브라우저 저장소에만 남습니다. 운영자에게 전송되지 않습니다. <a href="my.html">내 카드</a> 아래의 버튼으로 한 번에 지울 수 있습니다.</p>
<h2>2. 쿠키와 Google AdSense</h2><p>이 사이트는 Google AdSense를 사용합니다. Google을 포함한 제3자 공급업체는 쿠키를 사용해 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 보여 줄 수 있습니다.</p><ul><li>거부를 누르면 광고 코드를 불러오지 않습니다.</li><li>동의를 누르면 맞춤 광고가 나올 수 있습니다.</li><li>아직 고르지 않았다면 맞춤이 아닌 광고로 요청합니다.</li></ul><p><a href="https://adssettings.google.com/">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있고, <a href="https://policies.google.com/technologies/partner-sites">Google이 정보를 쓰는 방식</a>도 볼 수 있습니다.</p><button type="button" class="btn" id="cookieReset">쿠키 선택 다시 하기</button>
<h2>3. 접속 기록</h2><p>사이트를 제공하는 Vercel이 보안과 운영을 위해 IP 주소와 브라우저 정보 같은 접속 기록을 처리할 수 있습니다.</p>
<h2>4. 외부 링크</h2><p>카드사 링크를 누르면 카드사 사이트로 이동합니다. 그곳의 정보 처리는 해당 사이트의 방침을 따릅니다.</p>
<h2>5. 문의</h2><p>메일로 문의하면 답장하는 데만 메일 주소를 사용합니다. <a href="mailto:{MAIL}">{MAIL}</a></p>''')
info('terms.html','카드결이 제공하는 정보의 성격과 이용 조건입니다.',f'''<p>카드결(이하 사이트)이 제공하는 정보를 이용할 때의 조건입니다. {DATEK}부터 적용합니다.</p><h2>1. 서비스의 성격</h2><p>사이트는 신용카드 정보를 제공할 뿐 카드 발급을 중개하거나 대행하지 않으며, 금융 자문을 제공하지 않습니다. 카드사 링크는 단순 연결입니다.</p><h2>2. 정보의 정확성</h2><p>연회비, 혜택, 전월 실적은 각 페이지에 적힌 확인일 기준이며 실제와 다를 수 있습니다. 예상 할인액은 공개한 계산식에 따른 최대 예상치입니다. 카드 발급과 이용에 대한 결정과 책임은 이용자에게 있습니다.</p><h2>3. 저작권</h2><p>사이트의 글과 표, 디자인의 저작권은 운영자에게 있습니다. 출처를 밝히고 일부를 인용할 수 있지만 전체를 복제해 다시 올릴 수 없습니다. 카드 이름과 상표는 각 카드사의 것입니다.</p><h2>4. 광고</h2><p>사이트는 Google AdSense 같은 제3자 광고를 실을 수 있습니다. 광고 상품의 거래는 이용자와 광고주 사이의 일입니다.</p><h2>5. 문의</h2><p><a href="mailto:{MAIL}">{MAIL}</a></p>''')
info('404.html','찾는 페이지가 없습니다.','<p>주소가 바뀌었거나 없는 페이지입니다.</p><div class="row"><a class="btn p" href="index.html">카드 비교로 가기</a><a class="btn" href="find.html">내 카드 찾기</a></div>',index=False)
# ---------- 자바스크립트·설정 파일 ----------
KEEP=['id','n','iss','ik','col','fee','T','st','gt','tag','rows','lose','exc','dxt','nomin','ex','bx','dx','r','opt','pv','calc']
(ROOT/'assets/js').mkdir(exist_ok=True)
(ROOT/'assets/js/data.js').write_text('window.CG='+json.dumps(dict(date=DATE,cards=[{k:c[k] for k in KEEP if k in c} for c in order],cats=CATS,prof=PROF,gloss=dict(GL)),ensure_ascii=False,separators=(',',':'))+';\n')
for f in JS:shutil.copy(ST/f,ROOT/'assets/js'/f)
(ROOT/'assets/js/main.js').unlink(missing_ok=True);shutil.copy(ST/'style.css',ROOT/'assets/css/style.css')
(ROOT/'sw.js').write_text((ST/'sw.js').read_text().replace('__V__',VER))
(ROOT/'manifest.webmanifest').write_text(json.dumps(dict(name='카드결 신용카드 비교',short_name=NAME,start_url='/',scope='/',display='standalone',lang='ko',background_color='#F7F5F0',theme_color='#14171F',icons=[dict(src=f'/assets/img/icon-{n}.png',sizes=f'{n}x{n}',type='image/png',purpose='any') for n in(192,512)]+[dict(src='/assets/img/icon-maskable-512.png',sizes='512x512',type='image/png',purpose='maskable')],shortcuts=[dict(name='내 카드 찾기',url='/find.html'),dict(name='내 카드',url='/my.html')]),ensure_ascii=False,indent=1))
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{URL}{p}</loc><lastmod>{DATE}</lastmod></url>\n' for p,_,_ in sorted(PAGES))+'</urlset>\n')
(ROOT/'llms.txt').write_text(f'# {NAME}\n\n> 신용카드 {len(CARDS)}종의 연회비, 전월 실적, 월 한도와 소비액별 예상 할인액을 정리한 한국어 정보 사이트입니다. 기준일 {DATE}.\n\n## 페이지\n'+''.join(f'- [{html.unescape(t)}]({URL}{p}): {d}\n' for p,t,d in PAGES))
(ROOT/'llms-full.txt').write_text(f'# {NAME} 전체 카드 자료 ({DATE})\n\n'+'\n'.join(f"## {c['iss']} {c['n']}\n상태: {STAT[c['st']] or '상품 안내 확인'} / 신뢰: {c['gt']}\n연회비: "+', '.join(f'{n} {won(f)}' for n,f in c['fees'])+f"\n전월 실적: {needt(c)}\n"+'\n'.join(f'- {r[0]}: {r[1]} (월 한도 {r[2]})' for r in c['rows'])+f"\n해설: {c['note']}\n피해야 할 사람: {c['lose']}\n주소: {URL}card/{c['id']}/\n" for c in CARDS))
v=json.loads((ROOT/'vercel.json').read_text())
if not any(h['source']=='/sw.js' for h in v['headers']):v['headers'].append(dict(source='/sw.js',headers=[dict(key='Cache-Control',value='no-cache')]))
(ROOT/'vercel.json').write_text(json.dumps(v,indent=2)+'\n')
print(len(PAGES),'쪽 색인, 버전',VER,{k:gc(k) for k in 'ABC'})
