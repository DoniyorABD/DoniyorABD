"""Generate the public GitHub profile card. Python standard library and GitHub CLI."""
from base64 import b64encode
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from math import sin, cos, pi, log1p

from xml.etree import ElementTree
import hashlib
import json
import os
import sys
import re
import subprocess

LOGIN = "DoniyorABD"
REPO = f"{LOGIN}/{LOGIN}"
ASSETS = f"repos/{REPO}/contents/assets"

def api(path, payload=None, method='POST'):
    cmd = ['gh', 'api', path]
    if payload is not None:
        cmd.extend(['--method', method, '--input', '-'])
    response = subprocess.check_output(cmd, input=json.dumps(payload).encode() if payload else None)
    data = json.loads(response)
    if data.get('errors'):
        raise RuntimeError(data['errors'])
    return data

SUMMARY = "data/private-summary.json"
EXTENSIONS = {
  "py": "Python",
  "pyi": "Python",
  "ts": "TypeScript",
  "tsx": "TypeScript",
  "mts": "TypeScript",
  "cts": "TypeScript",
  "js": "JavaScript",
  "jsx": "JavaScript",
  "mjs": "JavaScript",
  "cjs": "JavaScript",
  "css": "CSS",
  "scss": "SCSS",
  "rs": "Rust",
  "go": "Go",
  "dart": "Dart",
  "sql": "SQL",
  "html": "HTML",
  "htm": "HTML",
  "sh": "Shell",
  "bash": "Shell",
  "ps1": "PowerShell",
  "swift": "Swift",
  "c": "C",
  "cpp": "C++",
  "cc": "C++",
  "kt": "Kotlin",
  "java": "Java",
  "cs": "C#",
  "php": "PHP",
  "vue": "Vue",
  "rb": "Ruby",
  "lua": "Lua",
  "pl": "Perl",
  "r": "R",
  "zig": "Zig",
  "svelte": "Svelte",
  "scala": "Scala",
  "ex": "Elixir",
  "exs": "Elixir",
  "m": "Objective-C",
  "mm": "Objective-C++",
  "h": "C/C++",
  "hpp": "C++"
}
SKIP = set('node_modules .next dist build vendor .venv venv target coverage generated staticfiles __pycache__ .dart_tool third_party .nuxt out .output .cache .tox site-packages bower_components'.split())
DATE_KEYS = ('commits', 'last_commit', 'issues', 'pulls', 'reviews')

def read(path):
    # Do not forward API responses or request URLs to logs on failure.
    p = subprocess.run(['gh', 'api', path], capture_output=True)
    if p.returncode:
        raise RuntimeError('GitHub metadata request failed. No summary written.')
    return json.loads(p.stdout)

def pages(path):
    sep = '&' if '?' in path else '?'
    for page in range(1, 1001):
        batch = read(f'{path}{sep}per_page=100&page={page}')
        yield from batch
        if len(batch) < 100:
            return
    raise RuntimeError('Pagination incomplete')

STACK_RULES = {
    "Next.js": r"(^|/)next\.config\.[cm]?[jt]s$",
    "Vite": r"(^|/)vite\.config\.[cm]?[jt]s$",
    "Tailwind CSS": r"(^|/)tailwind\.config\.[cm]?[jt]s$",
    "Payload CMS": r"(^|/)payload\.config\.[jt]s$",
    "Alembic": r"(^|/)alembic\.ini$",
    "Cargo": r"(^|/)cargo\.toml$",
    "Docker": r"(^|/)(dockerfile([.-].*)?|(docker-)?compose([.-].*)?\.ya?ml)$",
    "GitHub Actions": r"^\.github/workflows/[^/]+\.ya?ml$",
    "Jenkins": r"(^|/)jenkinsfile([.-].*)?$",
    "Nginx": r"(^|/)nginx\.conf$",
    "Playwright": r"(^|/)playwright\.config\.[cm]?[jt]s$",
    "Vitest": r"(^|/)vitest\.config\.[cm]?[jt]s$",
    "pytest": r"(^|/)(pytest\.ini|conftest\.py)$",
    "Prisma": r"(^|/)schema\.prisma$",
    "Nuxt": r"(^|/)nuxt\.config\.[cm]?[jt]s$"
}
STACK_LABELS = set(EXTENSIONS.values()) | set(STACK_RULES)

def summarize(repos, start, end):
    result = dict(as_of=end, repositories=0, stars=0, bytes=Counter(), stack=Counter())
    result.update(hours=[0]*24,weekdays=[0]*7,prior=0,workflows=0)
    prior=(date.fromisoformat(start)-timedelta(days=365)).isoformat()
    result.update({key:Counter() for key in DATE_KEYS})
    for repo in repos:
        result['repositories'] += 1
        result['stars'] += repo['stargazers_count']
        if repo['fork'] or repo['size']==0:
            continue
        endpoint = 'repos/' + LOGIN + '/' + repo['name']
        if repo['name'].casefold() != LOGIN.casefold():
            from urllib.parse import quote
            ref = quote(repo['default_branch'], safe='')
            tree = read(f'{endpoint}/git/trees/{ref}?recursive=1')
            if tree['truncated']:
                raise RuntimeError('Incomplete file metadata')
            found, sizes = set(), Counter()
            for entry in tree['tree']:
                if entry['type'] != 'blob' or not entry.get('size'):
                    continue
                path = entry['path'].lower()
                if SKIP.intersection(path.split('/')) or re.search(r'\.(min|generated|bundle|g|freezed)\.[^.]+$',path):
                    continue
                if re.fullmatch(STACK_RULES['GitHub Actions'],path):
                    result['workflows'] += 1
                found.update(tool for tool, pattern in STACK_RULES.items() if re.search(pattern, path))
                lang = EXTENSIONS.get(path.rsplit('.',1)[-1])
                if lang:
                    result['bytes'][lang] += entry['size']
                    sizes[lang] += entry['size']
            found.update(lang for lang, size in sizes.items() if size >= 4096)
            result['stack'].update(found)
        latest = ''
        for commit in pages(f'{endpoint}/commits?author={LOGIN}&since={prior}T00:00:00Z'):
            if (commit.get('author') or {}).get('login') != LOGIN:
                continue
            day = commit['commit']['author']['date'][:10]
            if prior <= day < start:
                result['prior']+=1
            if start <= day <= end:
                local = datetime.fromisoformat(commit['commit']['author']['date'].replace('Z','+00:00')).astimezone(timezone(timedelta(hours=5)))
                result['hours'][local.hour]+=1
                result['weekdays'][local.weekday()]+=1
                result['commits'][day] += 1
                latest = max(day,latest)
        if latest:
            result['last_commit'][latest] += 1
    return result

def validate(data):
    extra={'prior','hours','weekdays','workflows'}
    if set(data) & extra and not extra.issubset(data):
        raise ValueError('Incomplete activity metadata')
    if set(data) - extra - {'stack'} != {'as_of','repositories','stars','bytes',*DATE_KEYS}:
        raise ValueError('Unexpected fields')
    def check_number(value):
        if type(value) is not int or value < 0:
            raise ValueError('Invalid count')
    def check_day(key):
        if date.fromisoformat(key).isoformat() != key:
            raise ValueError('Invalid date')
    check_day(data['as_of'])
    for key in ('repositories','stars'):
        check_number(data[key])
    for lang,size in data['bytes'].items():
        if lang not in EXTENSIONS.values():
            raise ValueError('Unknown language')
        check_number(size)
    for tool, count in data.get('stack', {}).items():
        check_number(count)
        if tool not in STACK_LABELS or count > data['repositories']:
            raise ValueError('Invalid stack count')
    for key in DATE_KEYS:
        for day,count in data[key].items():
            check_day(day)
            check_number(count)
    if 'hours' in data:
        check_number(data['prior'])
        check_number(data['workflows'])
        for k,size in [('hours',24),('weekdays',7)]:
            if type(data[k]) is not list or len(data[k])!=size:
                raise ValueError('Invalid time series')
            for n in data[k]:
                check_number(n)
            if sum(data[k])!=sum(data['commits'].values()):
                raise ValueError('Activity totals differ')
    return data

def refresh_private(now):
    """Run locally with gh signed in to the owner. Emit aggregate JSON only."""
    from urllib.parse import quote
    if 'GITHUB_ACTIONS' in os.environ or read('user')['login'] != LOGIN:
        raise RuntimeError('Use the owner account locally')
    first = (now.date()-timedelta(days=364)).isoformat()
    end = now.date().isoformat()
    repos = list(pages('user/repos?affiliation=owner&visibility=private'))
    if not repos or any(r['owner']['login'] != LOGIN or not r['private'] for r in repos):
        raise RuntimeError('Unexpected repository selection')
    result = summarize(repos, first, end)
    for key,filter_ in [('issues',f'is:issue author:{LOGIN} created:>={first}'),
                        ('pulls',f'is:pr author:{LOGIN} created:>={first}'),
                        ('reviews',f'is:pr reviewed-by:{LOGIN} updated:>={first}')]:
        q = quote(f'user:{LOGIN} is:private {filter_}')
        for page in range(1,11):
            batch = read(f'search/issues?q={q}&per_page=100&page={page}')
            if batch['incomplete_results'] or batch['total_count'] > 1000:
                raise RuntimeError('Incomplete issue search')
            for row in batch['items']:
                if key == 'reviews':
                    repo = row['repository_url'].split('/')[-1]
                    for v in pages(f"repos/{LOGIN}/{repo}/pulls/{row['number']}/reviews"):
                        day = (v.get('submitted_at') or '')[:10]
                        if (v.get('user') or {}).get('login') == LOGIN and first <= day <= end:
                            result[key][day] += 1
                else:
                    result[key][row['created_at'][:10]] += 1
            if page*100 >= batch['total_count']:
                break
    print(json.dumps(validate(result),sort_keys=True,indent=2))

def collect(now):
    from base64 import b64decode
    days = [now.date()-timedelta(days=i) for i in reversed(range(365))]
    start, end = days[0].isoformat(), days[-1].isoformat()
    raw = read(f'repos/{REPO}/contents/{SUMMARY}?ref=profile-metrics')
    private = validate(json.loads(b64decode(raw['content'])))
    user = read(f'users/{LOGIN}')
    repos = list(pages(f'users/{LOGIN}/repos?type=owner'))
    if len(repos) != user['public_repos']:
        raise RuntimeError('Incomplete public repository list')
    public = summarize(repos,start,end)
    counts = [sum(s['commits'].get(d.isoformat(),0) for s in [public,private]) for d in days]
    languages = Counter(public['bytes']) + Counter(private['bytes'])
    profile = [len(repos)+private['repositories'],user['followers'],user['following'],
               public['stars']+private['stars']]
    def count(group,key):
        return sum(v for d,v in group[key].items() if start <= d <= end)
    metrics = [('Public repos',len(repos)),('Private repos',private['repositories']),
               ('Public commits',count(public,'commits')),('Private commits',count(private,'commits')),
               ('Repos with commits',sum(count(s,'last_commit') for s in [public,private]))]
    query = """query($who:String!, $start:DateTime!, $end:DateTime!) {
      user(login:$who) { contributionsCollection(from:$start, to:$end) {
        totalPullRequestContributions totalIssueContributions totalPullRequestReviewContributions
      } }
    }"""
    v = dict(who=LOGIN,start=start+'T00:00:00Z',end=now.isoformat())
    a = api('graphql', dict(query=query,variables=v))['data']['user']['contributionsCollection']
    activity = [('Pull requests',a['totalPullRequestContributions']+count(private,'pulls')),
                ('Issues',a['totalIssueContributions']+count(private,'issues')),
                ('Reviews',a['totalPullRequestReviewContributions']+count(private,'reviews'))]
    stack = public['stack'] + Counter(private['stack']) if private.get('stack') else None
    return (days,counts,profile,metrics,languages,sum(languages.values()),user['id'],private['as_of'],activity), stack, public, private, repos

def streaks(counts):
    # Keep an unbroken streak through yesterday until today has ended.
    best = current = 0
    for value in (counts if counts[-1] else counts[:-1]):
        current = current + 1 if value else 0
        best = max(best, current)
    return current, best

def render(days, counts, profile, metrics, languages, total_size, user_id, snapshot, activity):
    white, muted, line = '#f6f6f3', '#b5b5b1', '#454544'
    mono = "font-family: 'Courier New', 'Liberation Mono', monospace"
    active = sum(n > 0 for n in counts)
    total = sum(counts)
    current, best = streaks(counts)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="716" viewBox="0 0 1080 716">',
           f'<title>{LOGIN} | {total:,} authored commits in 365 days, {active} active days, {best} day best streak</title>',
           '<defs><clipPath id="mask"><circle cx="79" cy="112" r="45"/></clipPath>',
           '<filter id="mono"><feColorMatrix type="saturate" values="0"/></filter>',
           '<linearGradient id="fill" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity=".01"/></linearGradient></defs>',
           '<rect width="1080" height="716" fill="#111110"/>']
    add = out.append
    def text(x, y, s, size=16, color=white, align='start', bold=False):
        weight = 'bold' if bold else 'normal'
        add(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{align}" style="{mono};font-weight:{weight}">{escape(str(s))}</text>')
    def path(d, stroke=line, width=1, fill='none', extra=''):
        add(f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" {extra}/>')
    def box(x,y,w,h,color):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1" fill="{color}"/>')
    def dot(x,y,r,color):
        add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
    def header(x,y,s):
        text(x,y,s,16,muted,bold=True)

    text(26,35,'$ github stats --user DoniyorABD',19,bold=True)
    text(1052,35,days[-1].strftime('%d %b %Y').upper()+'  /  UTC',16,muted,'end')
    path('M26 52H1054 M396 66V641 M26 384H1054 M26 652H1054',extra='stroke-dasharray="5 5"')
    # ASCII night owl, drawn without an external image request.
    for j,line in enumerate(["/|     |"+chr(92),"( '._.' )","( O   O )","|   V   |","( /___"+chr(92)+" )"," 'm---m' "]):
        add(f'<text xml:space="preserve" x="78" y="{80+j*15}" font-size="17" fill="{white}" text-anchor="middle" style="{mono};font-weight:bold">{escape(line)}</text>')
    text(142,94,'Doniyor Abduxakimov',20,bold=True)
    text(142,120,'@DoniyorABD',18,muted)
    text(142,146,'Tashkent, Uzbekistan',16,muted)
    for i,(num,key) in enumerate(zip(profile,['Repos','Followers','Following','Stars'])):
        x=[60,152,256,349][i]
        text(x,205,f'{num:,}',25,white,'middle',True)
        text(x,228,key,15,muted,'middle')
    path('M26 249H373')
    text(28,280,'COMMITS',16,muted,bold=True)
    text(28,326,f'{total:,}',42,bold=True)
    text(28,355,'Last 365 days',16,muted)
    for x,num,key in [(231,current,'Current'),(330,best,'Best')]:
        text(x,280,key,16,muted,'middle')
        text(x,322,num,31,white,'middle',True)
        text(x,355,'day' if num==1 else 'days',16,muted,'middle')
    header(420,84,'DAILY COMMITS')
    text(1052,84,f'{sum(counts[-31:]):,} in 31 days',17,white,'end',True)
    peak=max(2,max(counts[-31:]))
    peak+=peak%2
    for n in [0,peak//2,peak]:
        y=196-90*n/peak
        text(455,y+5,n,13,muted,'end')
        path(f'M465 {y}H1046',extra='stroke-dasharray="3 4"')
    pts=[(465+i*19.3,round(196-90*v/peak,2)) for i,v in enumerate(counts[-31:])]
    curve='M'+'L'.join(f'{x:.1f} {y}' for x,y in pts)
    path(curve+'V196H465Z','none',0,'url(#fill)')
    path(curve,white,2)
    for i,(x,y) in enumerate(pts):
        dot(x,y,2.6 if i<30 else 4,white)
        if i%6==0:
            text(x,218,days[i-31].strftime('%d %b'),13,muted,'middle')
    header(420,257,'COMMIT CALENDAR')
    text(1052,257,f'{active} active days',17,white,'end',True)
    shades=['#292928','#61615f','#989894','#c4c4bf','#fafaf6']
    offset=(days[0].weekday()+1)%7
    for i,(day,val) in enumerate(zip(days,counts)):
        col,row=divmod(i+offset,7)
        x=465+col*11
        if day.day==1 and col<51:
            text(x,281,day.strftime('%b'),13,muted)
        level=0 if val==0 else 1+round(3*log1p(val)/log1p(max(counts)))
        box(x,289+11*row,9,9,shades[level])
    for row,key in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:
        text(454,298+11*row,key,13,muted,'end')

    header(27,417,'PUBLIC + PRIVATE')
    for i,(label,value) in enumerate(metrics):
        text(28,458+i*33,label,17)
        text(364,458+i*33,f'{value:,}',19,white,'end',True)
    header(420,417,'LANGUAGES  /  EST. SOURCE BYTES')
    rows=languages.most_common(5)
    if len(languages)>5:
        rows.append(('Other',total_size-sum(num for _,num in rows)))
    if not rows:
        text(420,459,'No language data yet',16,muted)
    for i,(lang,num) in enumerate(rows):
        share=num/total_size
        y=443+29*i
        text(420,y+10,lang[:14],16)
        box(568,y,171,10,'#353534')
        box(568,y,round(171*share,2),10,white)
        text(822,y+10,f'{share:.1%}',16,white,'end')
    text(420,627,'Excludes forks, builds and profile assets',15,muted)
    header(873,417,'ACTIVE DAYS')
    for i in range(60):
        a=i*2*pi/60
        s,c=sin(a),cos(a)
        path(f'M{931+61*s:.2f} {514-61*c:.2f}L{931+74*s:.2f} {514-74*c:.2f}',
             white if i<round(60*active/365) else '#434341',4)
    text(931,523,f'{active/365:.0%}',28,white,'middle',True)
    text(931,624,f'{active} / 365',16,muted,'middle')
    text(28,628,f'Private snapshot: {snapshot}',15,muted)
    for i,(key,value) in enumerate(activity):
        x=28+i*351
        text(x,691,key.upper(),16,muted,bold=True)
        text(x+300,691,f'{value:,}',21,white,'end',True)
    add('</svg>')
    svg='\n'.join(out).encode()
    ElementTree.fromstring(svg)
    return svg

def render_stack(stack):
    """Render aggregate counts only. All labels come from the fixed catalog."""
    groups = [
        ('LANGUAGES', sorted(set(EXTENSIONS.values()))),
        ('WEB + BUILD', ['Next.js','Vite','Tailwind CSS','Payload CMS','Alembic','Cargo','Prisma','Nuxt']),
        ('TEST + DEPLOY', ['Docker','GitHub Actions','Jenkins','Nginx','Playwright','Vitest','pytest']),
    ]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="368" viewBox="0 0 1080 368">',
           '<title>Tech stack by number of repositories</title>',
           '<style>text{font-family:"Courier New","Liberation Mono",monospace}.cursor{animation:blink 1.6s steps(2) infinite}@keyframes blink{50%{opacity:0}}@media(prefers-reduced-motion:reduce){.cursor{animation:none}}</style>',
           '<rect width="1080" height="368" fill="#111110"/>']
    def label(x,y,s,size=17,shade='#f6f6f3',anchor='start',weight='normal'):
        out.append(f'<text x="{x}" y="{y}" fill="{shade}" font-weight="{weight}" text-anchor="{anchor}" font-size="{size}">{escape(str(s))}</text>')
    label(27,37,'$ stack --by-repo',21,weight='bold')
    out.append('<rect class="cursor" x="248" y="21" width="10" height="18" fill="#eee"/>')
    label(1053,36,'PUBLIC + PRIVATE  /  REPO COUNT',16,'#b5b5b1','end')
    out.append('<path d="M26 57H1054 M364 76V344 M716 76V344" stroke="#50504e" stroke-dasharray="5 5"/>')
    peak = max([1,*stack.values()])
    for col,(title,names) in enumerate(groups):
        x=28+352*col
        label(x,94,title,17,'#b5b5b1',weight='bold')
        rows=sorted((n for n in names if stack.get(n)),key=lambda n:(-stack[n],n))[:7]
        for i,name in enumerate(rows):
            y=130+34*i
            label(x,y,name,18)
            value=stack[name]
            n=max(1,round(12*value/peak))
            for k in range(12):
                color='#dededb' if k<n else '#373735'
                out.append(f'<rect x="{x+165+k*9}" y="{y-11}" width="6" height="11" fill="{color}"/>')
            label(x+313,y,value,18,anchor='end',weight='bold')
    out.append('</svg>')
    svg='\n'.join(out).encode()
    ElementTree.fromstring(svg)
    return svg


class Panel:
    def __init__(self,height,title):
        self.out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{height}" viewBox="0 0 1080 {height}">',
                  f'<title>{escape(title)}</title>',
                  """<style>text{font-family:'Courier New','Liberation Mono',monospace}</style>""",
                  f'<rect width="1080" height="{height}" fill="#111110"/>']
    def label(self,x,y,value,size=16,c='#eeeeeb',a='start',weight=500):
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{c}" text-anchor="{a}" font-weight="{weight}" font-size="{size}">{escape(str(value))}</text>')
    def bar(self,x,y,w,h,c='#d8d8d5'):
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c}"/>')
    def path(self,d,c='#464644',fill='none',width=1):
        self.out.append(f'<path d="{d}" stroke="{c}" fill="{fill}" stroke-width="{width}"/>')
    def finish(self):
        data='\n'.join(self.out+['</svg>']).encode()
        ElementTree.fromstring(data)
        return data

def public_diff(repos, since):
    # Only aggregate line counts, never patches or file names.
    query="""query($owner:String!, $repo:String!, $start:GitTimestamp!, $page:String) {
      repository(owner:$owner,name:$repo) {defaultBranchRef {target {
        ... on Commit {history(first:100,after:$page,since:$start) {
          nodes { additions deletions author {user { login }} }
          pageInfo {hasNextPage endCursor}
        }}
      }}}
    }"""
    added=removed=0
    for repo in repos:
        if repo['fork'] or not repo['size'] or repo['private']:
            continue
        values=dict(owner=LOGIN,repo=repo['name'],start=since.isoformat()+'T00:00:00Z')
        while True:
            res=api('graphql',dict(query=query,variables=values))
            ref=res['data']['repository']['defaultBranchRef']
            if not ref:
                break
            history=ref['target']['history']
            for row in history['nodes']:
                if ((row['author'] or {}).get('user') or {}).get('login')==LOGIN:
                    added+=row['additions']
                    removed+=row['deletions']
            if not history['pageInfo']['hasNextPage']:
                break
            values['page']=history['pageInfo']['endCursor']
    return added,removed

def breakdown(stats,public,private,lines):
    days,counts,profile,metrics,languages,total,_,snapshot,activity=stats
    q=Panel(690,'Commit trends, activity mix, local coding hours and public line changes')
    t=q.label
    gray='#b6b6b2'
    t(28,37,'$ activity --compare',21,weight=700)
    t(1052,36,'DEFAULT BRANCHES  /  365 DAYS',16,gray,'end')
    q.path('M28 57H1052 M28 184H1052 M28 427H1052 M28 590H1052 M608 199V410 M608 445V572')
    for i,(key,now,prev) in enumerate([('30 DAYS',sum(counts[-30:]),sum(counts[-60:-30])),('90 DAYS',sum(counts[-90:]),sum(counts[-180:-90])),('365 DAYS',sum(counts),private['prior']+public['prior'])]):
        x=30+i*351
        t(x,89,key,16,gray)
        t(x,129,f'{now:,}',32,weight=700)
        delta=f'{(now-prev)/prev:+.0%}' if prev else ('first activity' if now else 'no change')
        t(x,159,f'vs {prev:,} prior  /  {delta}',16,gray)
    t(28,218,'MONTHLY COMMITS',17,weight=700)
    t(582,218,'Latest month to date',14,gray,'end')
    months=Counter()
    for d,c in zip(days,counts):
        months[d.strftime('%Y-%m')]+=c
    recent=sorted(months.items())[-12:]
    for i,(m,n) in enumerate(recent):
        x=50+i*46
        h=115*n/max(1,max(months.values()))
        q.bar(x-13,371-h,26,max(1,h),'#f6f6f4' if i==11 else '#a8a8a4')
        if n:t(x,362-h,n,14,a='middle')
        t(x,397,date.fromisoformat(m+'-01').strftime('%b'),15,gray,'middle')
    t(633,218,'ACTIVITY MIX',17,weight=700)
    t(1047,218,'log scale',14,gray,'end')
    vals=[sum(counts),activity[0][1],activity[1][1],activity[2][1],metrics[-1][1]]
    def vertex(i,r):
        return 839+sin(i*2*pi/5)*r,321-cos(i*2*pi/5)*r
    def polygon(rs):
        return 'M'+'L'.join('%.2f %.2f'%vertex(i,r) for i,r in enumerate(rs))+'Z'
    for r in [16,32,48,64]:
        q.path(polygon([r]*5))
    for i in range(5):
        q.path('M839 321L%.2f %.2f'%vertex(i,64))
    q.path(polygon([64*log1p(n)/log1p(max(1,*vals)) for n in vals]),'#eeeeed','#dddddd35',2)
    for i,(key,(x,y)) in enumerate(zip(['Commits','PRs','Issues','Reviews','Repos'],[(839,245),(968,301),(926,405),(750,405),(710,301)])):
        t(x,y,f'{key} {vals[i]}',15,a='middle')
    t(28,462,'AUTHOR TIME  /  TASHKENT',16,weight=700)
    hours,week=([a+b for a,b in zip(public[key],private[key])] for key in ('hours','weekdays'))
    peak=hours.index(max(hours))
    t(582,462,f'Peak {peak:02}:00–{peak:02}:59',15,gray,'end')
    for i,v in enumerate(hours):
        h=64*v/max(1,max(hours))
        q.bar(32+i*23,543-h,16,max(h,1),'#f6f6f2' if i==peak else '#949490')
        if i%3==0:t(40+i*23,567,f'{i:02}',14,gray,'middle')
    for i,v in enumerate(week):
        x=661+60*i
        h=69*v/max(1,max(week))
        q.bar(x-14,543-h,28,max(1,h),'#f6f6f2' if v==max(week) else '#949490')
        t(x,535-h,v,14,a='middle')
        t(x,567,'Mon Tue Wed Thu Fri Sat Sun'.split()[i],14,gray,'middle')
    t(28,630,'PUBLIC LINES',17,weight=700)
    t(28,658,'365 days',15,gray)
    a,b=lines
    for i,(key,v) in enumerate([('ADDED',a),('REMOVED',b),('NET',a-b)]):
        x=289+i*266
        t(x,625,key,15,gray)
        t(x,660,f'{v:+,}' if i==2 else f'{v:,}',25,weight=700)
    return q.finish()

def badges(stats,public,private,history):
    days,counts,profile,metrics,languages,total,_,snapshot,activity=stats
    old=history.get('peaks',{})
    night=sum(v for d in (private,public) for i,v in enumerate(d['hours']) if i<5 or i>=22)
    rules=[('Polyglot',sum(v>=4096 for v in languages.values()),10,'languages'),
           ('Architect',profile[0],25,'repos'),
           ('Marathon',streaks(counts)[1],30,'days in a row'),
           ('Night Owl',night,100,'night commits'),
           ('Automator',public['workflows']+private['workflows'],20,'workflows'),
           ('Centurion',sum(counts),1000,'commits')]
    peaks={key:max(v,old.get(key,0)) for key,v,goal,unit in rules}
    history['peaks']=peaks
    score=sum(min(100,100*peaks[key]//goal) for key,v,goal,unit in rules)
    wins=sum(peaks[key]>=goal for key,v,goal,unit in rules)
    q=Panel(380,'Achievements and high scores')
    t=q.label
    t(28,39,'$ achievements',21,weight=700)
    t(1052,39,f'LEVEL {1+score//100:02}   /   {score} XP   /   {wins} OF 6 UNLOCKED',17,a='end')
    q.path('M26 60H1054 M369 78V356 M713 78V356 M28 211H1052')
    for i,(key,v,goal,unit) in enumerate(rules):
        x=30+(i%3)*344
        y=101+148*(i//3)
        value=peaks[key]
        won=value>=goal
        t(x,y,('[*] ' if won else '[ ] ')+key,21,'#fbfbf5' if won else '#c3c3be',weight=700)
        t(x,y+34,f'{value:,} / {goal:,} {unit}',16,'#bfbfba')
        for j in range(20):
            q.bar(x+15*j,y+54,12,10,'#eeeee9' if j<20*value//goal else '#414140')
        t(x,y+91,'UNLOCKED' if won else 'LOCKED',14,'#c4c4bf')
        t(x+298,y+91,f'{min(100,100*value//goal)} XP',14,a='end')
    return q.finish()

def evolution(stats,history):
    days,counts,profile,metrics,languages,total,_,snapshot,activity=stats
    mix=history['mix']
    today=days[-1].isoformat()
    for d in list(mix):
        if d[:7]==today[:7]:
            del mix[d]
    mix[today]=dict(languages)
    recent=sorted(mix)[-6:]
    q=Panel(436,'Language share by snapshot and commit milestones')
    t=q.label
    t(28,39,'$ language-history',20,weight=700)
    t(1052,39,'SHARE OF ESTIMATED SOURCE BYTES',15,'#b6b6b2','end')
    q.path('M28 58H1052 M28 309H1052')
    columns=[x for x,n in languages.most_common(4)]+['Other']
    for i,k in enumerate(columns):
        x=467+i*131
        t(x,86,k[:12],15,'#b6b6b2','middle')
    for j,d in enumerate(recent):
        row=mix[d]
        y=115+33*j
        t(28,y,date.fromisoformat(d).strftime('%b %Y'),16)
        left=137
        values=[row.get(k,0) for k in columns[:-1]]
        values.append(sum(row.values())-sum(values))
        for i,v in enumerate(values):
            fraction=v/max(1,sum(row.values()))
            q.bar(left,y-12,245*fraction,13,['#f8f8f3','#b4b4b1','#898989','#626262','#404040'][i])
            left+=245*fraction
            t(467+i*131,y,f'{fraction:.1%}',16,a='middle')
    t(28,342,'COMMIT MILESTONES  /  365 DAYS',16,'#b6b6b2')
    milestones=[]
    running=0
    for day,n in zip(days,counts):
        for mark in [1,100,250,500,750,1000,1500,2000,3000,5000,10000]:
            if running<mark<=running+n:milestones.append((mark,day))
        running+=n
    for i,(mark,when) in enumerate(milestones[-5:]):
        x=28+i*210
        t(x,381,f'#{mark:,}',21,weight=700)
        t(x,408,when.strftime('%d %b %Y'),15,'#b6b6b2')
    return q.finish()

def publish_assets(outputs):
    allowed={'dashboard.svg','stack.svg','activity.svg','history.json','evolution.svg','achievements.svg'}
    if not set(outputs).issubset(allowed):
        raise ValueError('Unexpected asset')
    head=read(f'repos/{REPO}/branches/main')['commit']['sha']
    current={e['name']:e['sha'] for e in read(f'{ASSETS}?ref={head}')}
    changes=[]
    for name,content in outputs.items():
        blob=hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()
        if current.get(name)!=blob:
            changes.append(dict(path='assets/'+name, contents=b64encode(content).decode()))
    if not changes:
        return
    query="""mutation($input: CreateCommitOnBranchInput!) {
      createCommitOnBranch(input:$input) {commit {oid}}
    }"""
    v=dict(branch=dict(repositoryNameWithOwner=REPO,branchName='main'),
           message=dict(headline='Update the public activity and achievement cards'),
           expectedHeadOid=head,fileChanges=dict(additions=changes))
    api('graphql',dict(query=query,variables={'input':v}))
    print('Published',len(changes),'updated assets')

if __name__ == '__main__':
    if sys.argv[1:] == ['--private-summary']:
        refresh_private(datetime.now(timezone.utc))
        sys.exit(0)
    assert os.environ['GITHUB_REPOSITORY']==REPO
    stats,stack,public,private,repos=collect(datetime.now(timezone.utc).replace(microsecond=0))
    outputs={'dashboard.svg':render(*stats)}
    if stack:
        outputs['stack.svg']=render_stack(stack)
    if 'hours' in private:
        from base64 import b64decode
        history=json.loads(b64decode(read(f'{ASSETS}/history.json?ref=main')['content']))
        outputs['achievements.svg']=badges(stats,public,private,history)
        outputs['evolution.svg']=evolution(stats,history)
        outputs['history.json']=(json.dumps(history,sort_keys=True,indent=2)+'\n').encode()
        outputs['activity.svg']=breakdown(stats,public,private,public_diff(repos,stats[0][0]))
    publish_assets(outputs)
