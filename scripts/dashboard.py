"""Generate the public GitHub profile card. Python standard library and GitHub CLI."""
from base64 import b64encode
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
from math import sin, cos, pi, log1p
from urllib.request import urlopen
from xml.etree import ElementTree
import hashlib
import json
import os
import subprocess

LOGIN = "DoniyorABD"
REPO = f"{LOGIN}/{LOGIN}"
CARD = f"repos/{REPO}/contents/assets/dashboard.svg"

QUERY = """
query($account: String!, $start: DateTime!, $end: DateTime!, $cursor: String) {
  user(login:$account) {
    databaseId
    followers { totalCount }
    following { totalCount }
    contributionsCollection(from:$start, to:$end) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalRepositoriesWithContributedCommits
    }
    repositories(first:50, after:$cursor, privacy:PUBLIC, ownerAffiliations:[OWNER]) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name isFork stargazerCount
        languages(first:50, orderBy:{field:SIZE, direction:DESC}) {
          totalSize
          edges { size node { name } }
        }
      }
    }
  }
}
"""

def api(path, payload=None, method='POST'):
    cmd = ['gh', 'api', path]
    if payload is not None:
        cmd.extend(['--method', method, '--input', '-'])
    response = subprocess.check_output(cmd, input=json.dumps(payload).encode() if payload else None)
    data = json.loads(response)
    if data.get('errors'):
        raise RuntimeError(data['errors'])
    return data

def collect(now):
    first = (now - timedelta(days=364)).replace(hour=0, minute=0, second=0, microsecond=0)
    variables = dict(account=LOGIN, start=first.isoformat(), end=now.isoformat())
    languages = Counter()
    total_size = stars = 0
    while True:
        u = api('graphql', dict(query=QUERY, variables=variables))['data']['user']
        repos = u['repositories']
        for repo in repos['nodes']:
            stars += repo['stargazerCount']
            if repo['isFork'] or repo['name'].lower() == LOGIN.lower():
                continue
            total_size += repo['languages']['totalSize']
            for lang in repo['languages']['edges']:
                languages[lang['node']['name']] += lang['size']
        if not repos['pageInfo']['hasNextPage']:
            break
        variables['cursor'] = repos['pageInfo']['endCursor']
    stats = u['contributionsCollection']
    daily = {d['date']: d['contributionCount'] for w in stats['contributionCalendar']['weeks']
             for d in w['contributionDays']}
    days = [first.date() + timedelta(days=i) for i in range(365)]
    counts = [daily[day.isoformat()] for day in days]
    metrics = [('Commits', stats['totalCommitContributions']),
               ('Pull requests', stats['totalPullRequestContributions']),
               ('Issues', stats['totalIssueContributions']),
               ('Reviews', stats['totalPullRequestReviewContributions']),
               ('Repos with commits', stats['totalRepositoriesWithContributedCommits'])]
    profile = [repos['totalCount'], u['followers']['totalCount'], u['following']['totalCount'], stars]
    return days, counts, profile, metrics, languages, total_size, u['databaseId']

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

def render(days, counts, profile, metrics, languages, total_size, user_id):
    white, muted, line = '#f6f6f3', '#b5b5b1', '#454544'
    mono = "font-family: 'Courier New', 'Liberation Mono', monospace"
    active = sum(n > 0 for n in counts)
    total = sum(counts)
    current, best = streaks(counts)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1080" height="678" viewBox="0 0 1080 678">',
           f'<title>{LOGIN} | {total:,} contributions in 365 days, {active} active days, {best} day best streak</title>',
           '<defs><clipPath id="mask"><circle cx="79" cy="112" r="45"/></clipPath>',
           '<filter id="mono"><feColorMatrix type="saturate" values="0"/></filter>',
           '<linearGradient id="fill" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#fff" stop-opacity=".01"/></linearGradient></defs>',
           '<rect width="1080" height="678" fill="#111110"/>']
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
    text(28,280,'CONTRIBUTIONS',16,muted,bold=True)
    text(28,326,f'{total:,}',42,bold=True)
    text(28,355,'Last 365 days',16,muted)
    for x,num,key in [(231,current,'Current'),(330,best,'Best')]:
        text(x,280,key,16,muted,'middle')
        text(x,322,num,31,white,'middle',True)
        text(x,355,'day' if num==1 else 'days',16,muted,'middle')
    header(420,84,'DAILY CONTRIBUTIONS')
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
    header(420,257,'CONTRIBUTION CALENDAR')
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

    header(27,417,'ACTIVITY  /  365 DAYS')
    for i,(label,value) in enumerate(metrics):
        text(28,458+i*33,label,17)
        text(364,458+i*33,f'{value:,}',19,white,'end',True)
    header(420,417,'LANGUAGES  /  CODE BYTES')
    rows=languages.most_common(5)
    if not rows:
        text(420,459,'No language data yet',16,muted)
    for i,(lang,num) in enumerate(rows):
        share=num/total_size
        y=447+33*i
        text(420,y+10,lang[:14],16)
        box(568,y,171,10,'#353534')
        box(568,y,round(171*share,2),10,white)
        text(822,y+10,f'{share:.1%}',16,white,'end')
    text(420,627,'Public projects excluding forks and profile',15,muted)
    header(873,417,'ACTIVE DAYS')
    for i in range(60):
        a=i*2*pi/60
        s,c=sin(a),cos(a)
        path(f'M{931+61*s:.2f} {514-61*c:.2f}L{931+74*s:.2f} {514-74*c:.2f}',
             white if i<round(60*active/365) else '#434341',4)
    text(931,523,f'{active/365:.0%}',28,white,'middle',True)
    text(931,624,f'{active} / 365',16,muted,'middle')
    text(28,628,'Streaks over the last 365 days',15,muted)
    add('</svg>')
    svg='\n'.join(out).encode()
    ElementTree.fromstring(svg)
    return svg

def publish(svg):
    # Never replace a concurrent change or write anything except the dashboard asset.
    names = subprocess.check_output(['gh','api',f'repos/{REPO}/contents/assets?ref=main','--jq','.[] | select(.name=="dashboard.svg") | .sha']).decode().strip()
    if names == hashlib.sha1(b'blob '+str(len(svg)).encode()+b'\0'+svg).hexdigest():
        return
    body=dict(message='Refresh GitHub profile statistics', branch='main', content=b64encode(svg).decode())
    if names:
        body['sha']=names
    data=api(CARD,body,'PUT')
    print('Updated dashboard',data['commit']['sha'])

if __name__ == '__main__':
    assert os.environ['GITHUB_REPOSITORY']==REPO
    publish(render(*collect(datetime.now(timezone.utc).replace(microsecond=0))))
