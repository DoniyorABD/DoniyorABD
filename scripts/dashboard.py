"""Generate the public GitHub profile card. Python standard library and GitHub CLI."""
from base64 import b64encode
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from math import sin, cos, pi, log1p
from urllib.request import urlopen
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
                found.update(tool for tool, pattern in STACK_RULES.items() if re.search(pattern, path))
                lang = EXTENSIONS.get(path.rsplit('.',1)[-1])
                if lang:
                    result['bytes'][lang] += entry['size']
                    sizes[lang] += entry['size']
            found.update(lang for lang, size in sizes.items() if size >= 4096)
            result['stack'].update(found)
        latest = ''
        for commit in pages(f'{endpoint}/commits?author={LOGIN}&since={start}T00:00:00Z'):
            if (commit.get('author') or {}).get('login') != LOGIN:
                continue
            day = commit['commit']['author']['date'][:10]
            if start <= day <= end:
                result['commits'][day] += 1
                latest = max(day,latest)
        if latest:
            result['last_commit'][latest] += 1
    return result

def validate(data):
    if set(data) - {'stack'} != {'as_of','repositories','stars','bytes',*DATE_KEYS}:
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
    return (days,counts,profile,metrics,languages,sum(languages.values()),user['id'],private['as_of'],activity), stack

def streaks(counts):
    # Keep an unbroken streak through yesterday until today has ended.
    best = current = 0
    for value in (counts if counts[-1] else counts[:-1]):
        current = current + 1 if value else 0
        best = max(best, current)
    return current, best

def avatar(user_id):
    if not user_id:
        return ''
    with urlopen(f'https://avatars.githubusercontent.com/u/{int(user_id)}?s=160', timeout=20) as f:
        mime = f.headers.get_content_type()
        image = f.read(120001)
    if mime not in ('image/png', 'image/jpeg', 'image/webp') or len(image) > 120000:
        return ''
    return 'data:' + mime + ';base64,' + b64encode(image).decode()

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
    pic = avatar(user_id)
    if pic:
        add(f'<image x="34" y="67" width="90" height="90" xlink:href="{pic}" clip-path="url(#mask)" filter="url(#mono)"/>')
    else:
        text(79,121,'[DA]',28,white,'middle',True)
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

def publish(filename, svg):
    if filename not in ('dashboard.svg', 'stack.svg'):
        raise ValueError('Unexpected asset')
    current = next((entry['sha'] for entry in read(f'{ASSETS}?ref=main') if entry['name']==filename),None)
    if current == hashlib.sha1(b'blob '+str(len(svg)).encode()+b'\0'+svg).hexdigest():
        return
    body=dict(message='Refresh GitHub profile statistics', branch='main', content=b64encode(svg).decode())
    if current:
        body['sha']=current
    data=api(f'{ASSETS}/{filename}',body,'PUT')
    print('Updated',filename,data['commit']['sha'])

if __name__ == '__main__':
    if sys.argv[1:] == ['--private-summary']:
        refresh_private(datetime.now(timezone.utc))
        sys.exit(0)
    assert os.environ['GITHUB_REPOSITORY']==REPO
    stats, stack = collect(datetime.now(timezone.utc).replace(microsecond=0))
    publish('dashboard.svg',render(*stats))
    if stack:
        publish('stack.svg',render_stack(stack))
