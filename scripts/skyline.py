"""Draw Tashkent using fixed-width type, plus weather from Open-Meteo."""
from datetime import datetime, timezone, timedelta
from urllib.request import urlopen, Request
from base64 import b64encode
from math import acos, tan, pi, cos
from xml.etree import ElementTree
import json
import subprocess
from html import escape
from random import Random


r=Random(716)
paper='#f4f4f2'
mid='#bcbcb9'
grey='#868683'
dim='#575754'
back='#111110'
css="""
text{font-family:'Courier New','Liberation Mono',monospace;white-space:pre;font-variant-ligatures:none}
@keyframes blink{50%{opacity:.12}}
.blink{animation:blink 1.4s steps(2) infinite}
.star{animation:blink 3s ease-in-out infinite}
@keyframes train{from{transform:translateX(-695px)}to{transform:translateX(975px)}}
.train{transform:translateX(164px);animation:train 22s linear -9s infinite}
@keyframes fall{to{transform:translate(-35px,70px)}}
@keyframes wind{50%{transform:translateX(24px)}}
.precip{animation:fall 1.1s linear infinite}.snow{animation-duration:6s}
.cloud{animation:wind 23s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-4px)}}
.bob{animation:bob 2.6s steps(4) infinite}
@keyframes cycle{0%,29%{opacity:1}32%,97%{opacity:0}100%{opacity:1}}
.term{opacity:0;animation:cycle 9s linear infinite}
.uz{opacity:1}.ru{animation-delay:-6s}.en{animation-delay:-3s}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""
def begin(h,title):
 global a
 a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{int(h*1.5)}" viewBox="0 0 960 {h}" xml:space="preserve">',f'<title>{escape(title)}</title>',f'<style>{css}</style>',f'<rect width="960" height="{h}" fill="{back}"/>']
def emit(s):a.append(s)
def txt(x,y,s,c=paper,size=16,bold=False,attrs=''):
 if not s.strip():return
 weight=' font-weight="bold"' if bold else ''
 emit(f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{c}"{weight} {attrs}>{escape(s)}</text>')
def art(x,y,lines,c=paper,size=16,step=15,bold=False):
 for j,l in enumerate(lines):txt(x,y+j*step,l,c,size,bold)
def group(name):emit(f'<g class="{name}">')
def close():emit('</g>')
def draw(day,condition):
 global r
 r=Random(716)
 begin(370,'Doniyor Abduxakimov | Tashkent | '+('Day' if day else 'Night')+' | '+condition)
 if day:
  for j in range(16):
   c=29-j
   emit(f'<rect y="{j*17}" width="960" height="17" fill="rgb({c},{c+2},{c+4})"/>')
  for j in range(-8,9):
   n=round(15*(1-(j/8.5)**2)**.5)
   txt(676-5.7*n,110+j*9,('+' if abs(j)>6 else '#')*(2*n),paper if condition=="Clear" else dim,9.5,True)
 else:
  # Moon
  for j in range(-8,9):
   s=''
   for i in range(-15,16):
    d=(i/15.3)**2+(j/8.4)**2
    if d>1:s+=' ';continue
    s+=r.choice(('@%#8' if d<.86 else '*+=') if (i+4)**2+(j*2+3)**2>43 else '#+%*')
   txt(590,117+j*9,s,grey,9.6,True)
  for i in range(42):
   x=r.randrange(580,940);y=r.randrange(31,190)
   if (584<x<833 and y>43) or 796<x<875:continue
   txt(x,y,r.choice(['.','+','*',':','.']),r.choice([mid,paper,grey]),r.choice([11,15]),False,f'class="star" style="animation-delay:-{i/5:.1f}s"')
 if condition in ('Fog','Rain','Storm','Clouds','Snow','Showers'):
  group('cloud')
  for cx,cy in [(571,62),(650,130),(852,75)]:
   art(cx,cy,["     .--.    ","  .-(    ).  "," (___.__)__) "],mid,13,11,True)
  close()
 if condition in ('Rain','Snow','Showers','Storm'):
  snowy=condition=='Snow'
  emit('<clipPath id="sky"><rect x="573" y="42" width="438" height="221"/></clipPath><g clip-path="url(#sky)">')
  group('precip snow' if snowy else 'precip')
  for j in range(-1,4):
   for i in range(26):
    txt(552+(i*117)%460-j*35,(i*37)%70+j*70,'*' if snowy else '/',grey,11)
  close()
  close()
 # Mountain ranges behind town
 for y,color in [(185,dim),(211,grey)]:
  lines=[[' ']*68 for _ in range(10)]
  j=5
  for i in range(68):
   delta=r.choice([-1,-1,0,1,1]) if 1<j<8 else (1 if j<=1 else -1)
   j+=delta
   lines[j][i]=('/' if delta<0 else chr(92) if delta>0 else '_')
   for k in range(j+1,10):lines[k][i]=r.choice('.:  ' if k-j>1 else ':,/')
  for line in lines:
   line[36:48]=[' ']*12
  art(570,y-44,[''.join(l) for l in lines],color,10,9)
 # Tower and skyline
 emit('<rect x="811" y="85" width="23" height="147" fill="#111110"/>')
 tower=[
 '            |            ',
 '            !            ',
 '           :|:           ',
 '           :|:           ',
 '          __|__          ',
 '         [=====]         ',
 '           /|'+chr(92)+'           ',
 '        ___|||___        ',
 '      .===========.      ',
 '      [#|#|#|#|#|#]      ',
 "       '-._____.-'       ",
 '          /|||'+chr(92)+'          ',
 '         / ||| '+chr(92)+'         ',
 '        /  |||  '+chr(92)+'        ',
 '       /  /|||'+chr(92)+'  '+chr(92)+'       ',
 '      /  / ||| '+chr(92)+'  '+chr(92)+'      ',
 '     /  /  |||  '+chr(92)+'  '+chr(92)+'     ',
 '    /  /   |||   '+chr(92)+'  '+chr(92)+'    ',
 '   /  /    |||    '+chr(92)+'  '+chr(92)+'   ',
 ' _/__/____/|||'+chr(92)+'____'+chr(92)+'__'+chr(92)+'_ ']
 art(725,53,tower,paper,13,10,True)
 txt(818,43,'*',paper,14,True,'class="blink"')
 x=525
 while x<951:
  w=r.choice([4,5,6,7]);h=r.randint(2,6)
  if 733<x<887:h=1
  if x<560:h=2
  emit(f'<rect x="{x}" y="{253-h*10}" width="{w*7}" height="{(h+1)*10}" fill="{back}"/>')
  txt(x,257-h*10,'_'*w,mid,11.6)
  for j in range(h):
   txt(x,267-(h-j)*10,'|'+''.join(r.choice([':','.',' ','#']) for _ in range(w-2))+'|',grey if j%2 else mid,11.6)
  x+=7*w
 txt(28,34,'[ DONIYORABD ]',paper,16,True)
 txt(193,34,'/  TASHKENT  /  UTC+5',mid,16)
 txt(933,27,('SUN UP' if day else 'NIGHT')+'  /  '+condition.upper(),mid,14,True,'text-anchor="end"')
 # Hand-lettered ASCII logotype
 # Align each letter on its own fixed grid
 glyphs=[
 [' ______  ','|      ~ ','| $$$$$$~','| $$  ~$$','| $$  |$$','| $$  |$$','| $$__/$$','| $$   $$',' ~$$$$$$ '],
 ['  ______  ',' /      ~ ','|  $$$$$$~','| $$  | $$','| $$  | $$','| $$  | $$','| $$__/ $$',' ~$$    $$','  ~$$$$$$ '],
 [' __    __ ','|  ~  |  ~','| $$~ | $$','| $$$~| $$','| $$$$~ $$','| $$~$$ $$','| $$ ~$$$$','| $$  ~$$$',' ~$$   ~$$'],
 [' ______ ','|      ~',' ~$$$$$$','  | $$  ','  | $$  ','  | $$  ',' _| $$_ ','|   $$ ~',' ~$$$$$$'],
 [' __    __ ','|  ~  /  ~',' ~$$~/  $$','  ~$$  $$ ','   ~$$$$  ','   | $$   ','   | $$   ','   | $$   ','    ~$$   '],
 [' _______  ','|       ~ ','| $$$$$$$~','| $$__| $$','| $$    $$','| $$$$$$$~','| $$  | $$','| $$  | $$',' ~$$   ~$$']]
 logo=[''.join(glyphs[k][j] for k in [0,1,2,3,4,1,5]).replace('~',chr(92)) for j in range(9)]
 art(25,66,logo,paper,13.4,12.3,True)
 txt(28,204,'A B D U X A K I M O V',paper,25,True)
 for cl,line in [('uz','Financial specialist + software engineer'),('ru','Tracing inventory and price changes'),('en','Building ERP integrations and AI tools')]:
  group('term '+cl)
  txt(28,243,'> '+line,mid,18,True)
  txt(34+10.8*(2+len(line)),243,'_',paper,18,True,'class="blink"')
  close()

 group('train')
 cars=8
 art(0,277,['  '+'.------------.'*cars,'  '+'| []  []  [] |'*cars+chr(92),'  '+'|____________|'*cars+'_>','  '+'  oo      oo  '*cars],paper,10,8.8,True)
 close()
 txt(0,312,'='*135,mid,12)
 art(0,323,['+----------+'*12,('| /      '+chr(92)+' |')*12,('|/        '+chr(92)+'|')*12,'||        ||'*12],dim,12,10)
 emit('</svg>')
 data='\n'.join(a).encode()
 ElementTree.fromstring(data)
 return data

def observe(now):
    url = ('https://api.open-meteo.com/v1/forecast?latitude=41.31&longitude=69.28'
           '&current=weather_code,is_day&timezone=Asia%2FTashkent')
    try:
        with urlopen(Request(url,headers={'User-Agent':'Tashkent-profile/1.0'}),timeout=15) as f:
            current=json.load(f)['current']
        code=int(current['weather_code'])
        condition=('Clear' if code==0 else 'Clouds' if code<=3 else 'Fog' if code<=48 else
                   'Snow' if 71<=code<=77 or code in (85,86) else 'Storm' if code>=95 else 'Rain')
        if current['is_day'] not in (0,1):
            raise ValueError('Missing daylight')
        return bool(current['is_day']),condition
    except (OSError,ValueError,KeyError,TypeError):
        # Approximate local sunrise and sunset when weather is unavailable.
        decl=0.409*cos(2*pi*(now.timetuple().tm_yday-172)/365.24)
        half=12/pi*acos(-tan(41.31*pi/180)*tan(decl))
        return abs(now.hour+now.minute/60-12.38)<half,'Weather offline'

if __name__=='__main__':
    day,condition=observe(datetime.now(timezone(timedelta(hours=5))))
    svg=draw(day,condition)
    print('Tashkent', 'day' if day else 'night', condition)
    endpoint='repos/DoniyorABD/DoniyorABD/contents/assets/tashkent.svg'
    current=json.loads(subprocess.check_output(['gh','api',endpoint+'?ref=profile-metrics']))
    encoded=b64encode(svg).decode()
    if ''.join(current['content'].split())!=encoded:
        data=dict(message='Update Tashkent sky',content=encoded,branch='profile-metrics',sha=current['sha'])
        subprocess.run(['gh','api',endpoint,'-X','PUT','--silent','--input','-'],
                       input=json.dumps(data).encode(),check=True)
