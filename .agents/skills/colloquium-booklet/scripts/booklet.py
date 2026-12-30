import fitz as f
from fontTools.ttLib import TTFont,newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
def convert(k):
 ft=TTFont(k+'s.otf');gs=ft.getGlyphSet();glyphs={}
 for name in ft.getGlyphOrder():
  pen=TTGlyphPen(None);gs[name].draw(Cu2QuPen(pen,1,reverse_direction=True));glyphs[name]=pen.glyph()
 del ft['CFF '];ft.sfntVersion='\x00\x01\x00\x00';ft['glyf']=newTable('glyf');ft['glyf'].glyphs=glyphs;ft['loca']=newTable('loca')
 m=ft['maxp'];m.tableVersion=65536
 for a in 'maxZones maxTwilightPoints maxStorage maxFunctionDefs maxInstructionDefs maxStackElements maxSizeOfInstructions maxComponentElements maxComponentDepth'.split():setattr(m,a,0)
 m.maxZones=1;ft.save(k+'.ttf')
from fontTools import subset
import os, sys, json, tempfile, math
from pathlib import Path

config = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
if dest.exists():
    raise FileExistsError(dest)
cfg = json.loads(config.read_text(encoding='utf-8-sig'))
def local(name):
    return str(config.parent / name)
talks = cfg['talks']
if not 1<=len(cfg['title'])<=2:
    raise ValueError('표지 제목은 1~2행')
if not talks:
    raise ValueError('발표 정보 필요')
poster = f.open(local(cfg['poster']))
if (cfg.get('poster_header',True) or not cfg.get('brand_strip')) and (abs(poster[0].rect.width-540)>1 or abs(poster[0].rect.height-696)>1):
    raise ValueError('포스터 판형 확인 필요. poster_header=false와 brand_strip 사용')
D = f.open()
tmp = tempfile.TemporaryDirectory()
os.chdir(tmp.name)
W,H=595.28,841.89
def col(h):return tuple(x/255 for x in bytes.fromhex(h))
N=col('293F69');I=col('202A25');G=col('46544B');L=col('BCC7D8');K=col('FAF8F2')
fonts={}
characters = json.dumps(cfg,ensure_ascii=False) + Path(__file__).read_text(encoding='utf8') + '0123456789'
for k, family in zip('RBT',['SansCJK-Regular','SansCJK-Bold','SerifCJK-Bold']):
    path = Path(local(cfg.get('font_dir',os.environ.get('HK3_FONT_DIR','/usr/share/fonts/opentype/noto')))) / ('Noto'+family+'.ttc')
    font = TTFont(path,fontNumber=1)
    font.save(k+'.otf')
    ft = subset.load_font(k+'.otf',subset.Options())
    ss = subset.Subsetter()
    ss.populate(text=characters)
    ss.subset(ft)
    ft.save(k+'s.otf')
    convert(k)
    fonts[k]=f.Font(fontfile=k+'.ttf')

def page(bg=None):
    global p
    p=D.new_page(width=W,height=H)
    if bg:
        p.draw_rect(p.rect,color=None,fill=bg)

def t(x,y,s,z=11,k='R',c=I,right=False,width=None):
    if not s:
        return
    font=fonts[k]
    missing = {a for a in s if not font.has_glyph(ord(a))}
    if missing:
        raise ValueError(f'글꼴 확인 필요 {missing}')
    unit=font.text_length(s,fontsize=1)
    z=min(z,(width or (x-49 if right else 546-x))/unit)
    if z<8:
        raise ValueError('줄을 나누거나 문구 축약 필요 '+s)
    p.insert_text((x-z*unit if right else x,y),s,fontname='F'+k,fontfile=k+'.ttf',fontsize=z,color=c)

def rule(y,c=L,w=.55):
    p.draw_line((49,y),(546,y),color=c,width=w)

def foot(label):
    rule(796)
    t(49,815,label,9,'R',G,width=455)
    t(546,816,str(len(D)-front),11,'B',N,True)

def brand():
    page(K)
    if cfg.get('brand_strip'):
        p.show_pdf_page(f.Rect(0,706,W,809),f.open(local(cfg['brand_strip'])),0)
    else:
        p.show_pdf_page(f.Rect(0,706,W,809),poster,0,clip=f.Rect(0,603,540,696))
    if cfg.get('poster_header',True):
        p.show_pdf_page(f.Rect(0,16,336,89.86),poster,0,clip=f.Rect(0,0,305,67))
        p.draw_line((335,47),(546,47),color=N,width=1)
    else:
        rule(46,N,1)
        t(49,79,cfg['event'],14,'B',N)

brand()
t(49,163,cfg['series']+'     /     자료집',13,'B',N)
title=cfg['title']
t(49,251,title[0],39,'T')
if len(title)>1:
    t(36 if title[1].startswith('『') else 49,321,title[1],53,'T',N,width=315)
for img,rect in zip(cfg.get('photos',[]),[(390,291,546,550),(273,433,376,550)]):
    p.insert_image(f.Rect(rect),filename=local(img))
rule(582,N,1)
for y,key,size,k,color in [(621,'date',18,'B',N),(653,'place',14,'B',I),(678,'address',11,'R',G)]:
    t(49,y,cfg[key],size,k,color)
page(K)
p.show_pdf_page(f.Rect(0,37,W,805),poster,0)
count=math.ceil(len(talks)/4)
for _ in range(count):
    page()
if len(D)%2:
    page()
front=len(D)
starts=[]
bookmarks=[[1,'행사 포스터',2],[1,'발표 순서와 목차',3]]
for j,a in enumerate(talks,1):
    if len(D)%2:
        page()
    page(K)
    starts.append(len(D)-front)
    lines=a['title']
    if not 1<=len(lines)<=2:
        raise ValueError('제목은 1~2행')
    name=a['name']
    label=f"{j:02d}     {name}    /    "+a.get('short',lines[0])
    bookmarks.append([1,name+'  |  '+' '.join(lines),len(D)])
    t(49,78,f"제{j}발표     /     "+a['time'],14,'B',N)
    rule(104,N)
    for h,line in enumerate(lines):
        t(49,242+52*h,line,[31,24][h],'T',I if h else N)
    t(49,381,name,16,'B')
    t(49,411,a['affiliation'],12,'R',G)
    rule(475)
    foot(label)
    if not a.get('file'):
        t(49,514,'원고 수록 예정',13,'B',N)
        continue
    src=f.open(local(a['file']))
    if a.get('slides'):
        for i in range(0,len(src),2):
            page()
            t(49,55,f'제{j}발표    /    '+name,11,'B',N,width=140)
            t(546,55,lines[0],10,'R',G,True,336)
            rule(71,N)
            for m in range(i,min(i+2,len(src))):
                y=101+345*(m-i)
                p.show_pdf_page(f.Rect(38,y,557,y+292),src,m)
                t(546,y+310,f'{m+1:02d}   /   {len(src)}',9,'B',N,True)
            foot(label)
    else:
        for i,q in enumerate(src):
            page()
            clip=q.rect
            clip.y1=a.get('bottom',clip.y1)
            scale=min((W+0.05)/clip.width,790/clip.height)
            dx=max(0,(W-clip.width*scale)/2)
            p.show_pdf_page(f.Rect(dx,0,dx+clip.width*scale,clip.height*scale),src,i,clip=clip)
            foot(label)
if len(D)%2==0:
    page()
brand()
t(49,366,' '.join(title),26,'T',N)
rule(395,N)
t(49,433,cfg['event'],13,'B')
t(49,461,cfg['series'],12,'R',G)
for i in range(count):
    p=D[2+i]
    t(49,68,'발표 순서와 목차',25,'T',N)
    t(546,68,'사회   '+cfg['moderator'],11,'B',N,True,220)
    rule(91,N,1)
    for j in range(i*4,min(len(talks),i*4+4)):
        a=talks[j]
        y=129+130*(j%4)
        t(49,y,a['time'],11,'B',N,width=85)
        t(546,y,str(starts[j]),14,'B',N,True)
        for h,line in enumerate(a['title']):
            sub=h and line.startswith('―')
            t(142,y+23*h,line,11 if sub else 14,'R' if sub else 'B',width=365)
        t(142,y+58,a['name'],11,'B',width=55)
        t(204,y+58,a['affiliation'],10,'R',G)
        if not a.get('file'):
            t(142,y+81,'원고 수록 예정',10,'B',N)
        rule(y+92)
        p.insert_link(dict(kind=1,page=front+starts[j]-1,to=f.Point(0,0),**{'from':f.Rect(45,y-22,550,y+85)}))
    if i==count-1 and cfg.get('discussion'):
        t(49,651,cfg['discussion'],11,'B',N,width=85)
        t(142,651,'종합토론',14,'B')
        rule(681,N)
    t(49,735,cfg.get('note',''),10,'R',G)
D.set_toc(bookmarks)
D.set_metadata({'title':cfg['event']+' 자료집 | '+' '.join(title)})
D.set_page_labels([dict(startpage=0,prefix=''),dict(startpage=front,style='D',firstpagenum=1),dict(startpage=len(D)-1,prefix='')])
D.save(str(dest),garbage=4,deflate=True)
check=f.open(str(dest))
assert len(check)%2==0 and all(x%2 for x in starts)
assert [l['page'] for i in range(count) for l in check[2+i].get_links()]==[front+x-1 for x in starts]
print(len(check),starts)
os.chdir(config.parent)
tmp.cleanup()
