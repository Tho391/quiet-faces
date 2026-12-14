"""Run from project root with Pillow. Preserve stable style IDs and shared editor resources."""
from pathlib import Path
from copy import deepcopy
from math import sin,cos,pi
import xml.etree.ElementTree as ET
from PIL import Image,ImageFont,ImageDraw
p=Path('app/src/main/res')
d=p/'drawable-nodpi'
E=ET.SubElement
r=ET.parse(p/'raw/watchface.xml').getroot()
s=ET.parse(p/'values/strings.xml').getroot()
u,scene=r.find('UserConfigurations'),r.find('Scene')
a=u[0]
slots=scene.findall('ComplicationSlot')[:2]
launch=scene.find("Group[@name='Routes']")
del u[3:],a[:],scene[:]
def label(k,v):
 e=s.find(f"string[@name='{k}']")
 if e is None:e=E(s,'string',name=k)
 e.text=v
 return k
def box(x,y,w,h):return dict(x=str(x),y=str(y),width=str(w),height=str(h))
full=box(0,0,450,450)
def ambient(e,value=0):E(e,'Variant',mode='AMBIENT',target='alpha',value=str(value))
def branch(parent,name,expr):
 cond=E(parent,'Condition')
 E(E(cond,'Expressions'),'Expression',name=name).text=expr
 return E(cond,'Compare',expression=name),E(cond,'Default')
for k,v,default in [('ride','Motorcycle mode','FALSE'),('night','Auto night 18–06','TRUE'),('estimate','Estimated hours','TRUE')]:
 E(u,'BooleanConfiguration',id=k,displayName=label(k+'_setting',v),defaultValue=default)
styles=[(3,'mint',3),(15,'sprint',3),(4,'noir',0),(18,'beacon',2),(0,'tide',2),(21,'carbon',0),(16,'apex',1),(7,'signal',4),(1,'ember',1)]
u[2].set('displayName',label('time_color_label','Time color'))
personal=['branch','hex','horizon','fold','trinary','divide','spire','vault','ink']
for j,n in enumerate(personal):
 styles.append((30+j,n,[2,4,4,2,1,2,1,4,0][j]))
 label(n+'_label',n.title())
a.set('defaultValue','3');a.set('icon','icon_mint')
b=E(scene,'ListConfiguration',id='style')
sheet=Image.new('RGB',(900,1020),'#14171B')
def font(size,bold=False):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',size)
label('font_3','Compact')
u[1].set('icon','font_sample_0')
for num,option in enumerate(u[1]):
 key=f'font_sample_{num}'
 option.set('icon',key)
 option.set('screenReaderText',option.get('displayName'))
 sample=Image.new('RGB',(180,180),'black')
 pen=ImageDraw.Draw(sample)
 face=font(73,num==1)
 if num==3:face=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf',76)
 pen.text((90,68),'08','#FFFFFF' if num!=2 else '#BAC6CE',font=face,anchor='mm',stroke_width=1 if num==1 else 0)
 pen.text((90,127),['Original','Bold','Light','Compact'][num],'#AEF78A',font=font(24),anchor='mm')
 sample.save(d/(key+'.png'))
for item in [u[2],*u[2],*list(u)[3:]]:
 key='choice_'+item.get('id')
 item.set('icon',key)
 sample=Image.new('RGB',(128,128),'black')
 pen=ImageDraw.Draw(sample)
 glyph={'ride':'R','estimate':'~h','night':'PM'}.get(item.get('id'))
 if glyph:pen.text((64,64),glyph,'white',font=font(52,True),anchor='mm')
 else:
  colors=item.get('colors',u[2][0].get('colors')).split()
  for j,col in enumerate(colors):pen.pieslice((16,16,112,112),j*72,(j+1)*72,fill=col)
 sample.save(d/(key+'.png'))
# Samsung's editor can register each setting once at scene level.
fonts=E(scene,'ListConfiguration',id='typeface')
choices=[]
for j in range(4):
 cond=E(E(fonts,'ListOption',id=str(j)),'Condition')
 choices.append((cond,E(cond,'Expressions')))
for i,(idx,n,channel) in enumerate(styles):
 c=u[2][0].get('colors').split()[channel]
 E(a,'ListOption',id=str(idx),displayName=n+'_label',screenReaderText=n+'_label',icon='icon_'+n)
 g=E(E(b,'ListOption',id=str(idx)),'Group',name=n,**full)
 # Draw at 3× resolution to keep the narrow strokes clean at watch size.
 canvas=Image.new('RGB',(1350,1350))
 pen=ImageDraw.Draw(canvas)
 def line(points,ink=c,w=2):
  pen.line([(round(x*3),round(y*3)) for x,y in points],ink,round(w*3),joint='curve')
 def dot(x,y,r,ink=c):
  pen.ellipse(tuple(round(z*3) for z in (x-r,y-r,x+r,y+r)),ink)
 def arc(radius,start,end,ink=c,w=2):
  pen.arc(((225-radius)*3,)*2+((225+radius)*3,)*2,start,end,ink,w*3)
 def shade(k):return tuple(round(int(c[j:j+2],16)*k) for j in (1,3,5))
 for side in [-1,1]:
  def pt(t,r):return (225+side*r*cos(t),225+r*sin(t))
  def xy(x,y):return (225+side*x,y)
  base=0 if side==1 else 180
  if n in ('mint','signal'):
   for j in range(-16,17):
    if n=='signal' and j%2:continue
    t=j*.061
    line([pt(t,185 if j%4==0 else 199),pt(t,207)],c if j%4==0 else shade(.48),5 if n=='signal' else 2)
   if n=='signal':arc(215,base-20,base+20,c,2)
  if n=='beacon':
   for j in range(-2,3):arc(206,base+j*22-9,base+j*22+9,shade(1-abs(j)*.3),8)
  if n=='apex':
   for j in range(3):
    x=225+side*184;y=171+j*43
    line([(x-10,y+11),(x,y),(x+10,y+11)],shade(1-j*.24),4)
  if n=='sprint':
   for j in range(3):
    x=225+side*116+j*13-13
    line([(x-6,132),(x+5,108)],shade(.5+.25*j),7)
  if n=='ember':
   for j in range(8):line([pt(t/100,211-j*4+4*sin(t*.14+j*.23)) for t in range(-95,96)],shade(1-j*.105),1.6)
  if n=='carbon':
   for y in [142,293]:
    line([xy(7,y),xy(121,y)],shade(.35),1)
    line([xy(121,y),xy(136,y)],c,3)
  if n=='branch':
   line([xy(177,131),xy(190,144),xy(190,286),xy(170,306)],shade(.6))
   line([xy(190,179),xy(207,196),xy(207,241),xy(190,258)],c)
   for X,Y in [(177,131),(190,179),(190,258),(170,306)]:
    dot(*xy(X,Y),5);dot(*xy(X,Y),2,'black')
  if n=='hex':
   for row in range(4):
    for col in range(3-row//2):
     x=98+col*28+(row%2)*14;y=72+row*21
     if x*x+(225-y)**2>199**2:continue
     line([xy(x+14*cos(t*pi/3+pi/6),y+14*sin(t*pi/3+pi/6)) for t in range(7)],shade(.38+row*.18),1.5)
     if row==2 and col==1:dot(*xy(x,y),6)
  if n=='fold':
   for j in range(6):
    line([xy(65+j*12,145-j*11),xy(143+j*5,145-j*3),xy(184+j*4,178+j*8)],shade(1-j*.13),2)
    line([xy(67+j*13,290+j*9),xy(151+j*5,290+j*3),xy(184+j*4,258-j*7)],shade(1-j*.13),2)
  if n=='ink':
   for j in range(30):
    t=(j-15)*.062
    line([pt(t,178+(j*17)%25),pt(t,214)],shade(.38+(j%4)*.19),1+j%3)
   for j in range(5):
    for k in range(10-j):dot(*xy(72+k*8,135-j*8),2.6-j*.43)
  if n=='vault':
   for k in range(4):arc(211-k*7,base-48+k*6,base+48-k*6,shade(1-.18*k),2)
   for j in [-1,1]:
    x,y=pt(.68*j,194);dot(x,y,7);dot(x,y,3,'black')
  if n=='divide':
   for j in range(8):
    x=91+j*12
    line([xy(x,144),xy(x,144-43+j*4)],shade(.9-j*.08),5)
   line([xy(0,291),xy(141,291)],c if side==1 else '#F1F7ED',3)
  if n=='spire':
   for j in range(12):
    y=145+j*14
    x=187+8*sin(j*.53)
    line([xy(x-6,y),xy(x+12,y-5)],shade(.42+.55*(j%4)/3),3)
   line([xy(180,140),xy(180,300)],shade(.5),1)
 if n=='horizon':
  for j in range(8):
   line([(x,299+j*2-32*sin(pi*(x-148)/154) if 148<x<302 else 299+j*2) for x in range(58,393)],shade(1-j*.105),1.2)
  for x,y in [(93,119),(117,90),(344,133),(129,140),(309,84),(329,97),(359,119)]:dot(x,y,1.6)
 if n=='trinary':
  for j in range(3):
   t=j*2*pi/3
   line([(225+106*cos(k*.02),293+12*sin(k*.02+t)) for k in range(316)],shade(.55+j*.18),1.4)
   dot(225+106*cos(t+.3),293+12*sin(2*t+.3),5+j)
 if n=='tide':
  for j in range(8):line([(x,281+j*4+8*sin(x/33+j*.32)) for x in range(39,411)],shade(1-j*.11),1.5)
 # Frame the date with paired illustrations, leaving the mode badge clear.
 def polygon(points,color):pen.polygon([(round(x*3),round(y*3)) for x,y in points],fill=color)
 for side in (-1,1):
  def mirror(x,y):return (225+side*x,y)
  def stroke(points,color=c,w=2):line([mirror(x,y) for x,y in points],color,w)
  def fill(points,color):polygon([mirror(x,y) for x,y in points],color)
  if n in ('mint','signal','vault','beacon'):
   angle=0 if side>0 else 180
   for j in [-1,1]:
    arc(190,angle+j*54-12,angle+j*54+12,shade(.38),2)
    arc(184,angle+j*54-5,angle+j*54+5,c,3)
   if n=='mint':
    fill([(209,211),(193,225),(209,239)],c)
    for j in range(5):stroke([(88+j*8,132),(95+j*8,119)],shade(1-.14*j),4)
   if n=='signal':
    for j in range(7):
     h=9+22*(.5+.5*cos(j*1.6))
     stroke([(94+8*j,137),(94+8*j,137-h)],shade(.55+.07*j),5)
   if n=='vault':
    for j in range(13):stroke([(101+j*4,133),(101+j*4,127-(j%3)*4)],c,2)
    dot(*mirror(188,224),7);dot(*mirror(188,224),4,'black')
   if n=='beacon':
    for j in range(4):arc(195-j*6,angle-24,angle+24,shade(.6-j*.12),2)
    for j in range(3):dot(*mirror(96+15*j,104),5-j,shade(1-j*.25))
  if n=='sprint':
   for j in range(8):
    t=(j-4)*.1
    line([(225+side*r*cos(t),225+r*sin(t)) for r in [191,213]],shade(.34+j*.075),4)
   for j in range(5):stroke([(8+j*15,286),(16+j*15,299)],shade(1-.15*j),7)
  if n=='noir':
   for j in (0,1):arc(205-j*6,(0 if side>0 else 180)-37,(0 if side>0 else 180)+37,shade(.52-j*.34),2)
   stroke([(82,103),(129,103)],shade(.6),1)
   dot(*mirror(82,103),3)
   fill([(0,284),(8,292),(0,300)],c)
  if n=='ember':
   for j in range(6):
    stroke([(88,140-j*4),(110,119-j*8),(129,137-j*4),(150,126-j*5)],shade(1-j*.13),3)
  if n=='apex':
   for j in range(3):
    pts=[(12,149),(56,121+j*9),(69,130+j*8),(105,84+j*19),(131,115+j*11),(145,98+j*17),(177,149)]
    fill(pts,shade([.31,.64,1][j]))
   fill([(104,85),(94,99),(104,94),(113,101)],'#FFE8BE')
   if n=='apex':
    for j in range(4):stroke([(30+j*22,298),(54+j*22,278)],shade(1-j*.18),3)
  if n=='carbon':
   for j in range(12):
    for k in range(4):
     x=94+j*6;y=96+k*9+((j%2)*4)
     if x*x+(225-y)**2<192**2:stroke([(x,y),(x+4,y-5)],shade(.23+.32*((j+k)%2)),3)
   for j in range(3):stroke([(174+j*8,177),(174+j*8,257)],shade(.55-j*.16))
  if n in ('horizon','trinary','tide'):
   x,y=mirror(118,105)
   if side>0:
    dot(x,y,23,c)
    if n=='tide':
     for j in range(5):line([(x-25,y+j*5),(x+25,y+j*5)],'black',j+1)
    else:
     dot(x-7,y-5,21,'black')
     line([(x-37,y+13),(x+34,y-9)],shade(.85),2)
   else:
    for j in range(24):
     x,y=mirror(85+j*37%62,78+j*29%61)
     dot(x,y,1+(j%5==0),shade(.55+.4*(j%3==0)))
    if n=='tide':
     for j in range(3):stroke([(94+j*12,94+j*10),(102+j*12,98+j*10),(110+j*12,94+j*10)],c,2)
   for j in range(7):dot(*mirror(192+4*sin(j),160+j*18),1.5,shade(.75))
  if n=='branch':
   for j in range(3):
    stroke([(179,154+j*9),(138-j*13,113+j*9),(94,113+j*9)],shade(.8-j*.18))
    dot(*mirror(94,113+j*9),3)
   stroke([(0,288),(83,288),(98,303),(160,303)],shade(.5))
   dot(*mirror(83,288),5)
  if n=='hex':
   for j in range(4):
    for k in range(2):
     x=20+32*j+16*k;y=283+25*k
     fill([(x+16*cos(t*pi/3+pi/6),y+16*sin(t*pi/3+pi/6)) for t in range(6)],shade(.13+.12*((j+k)%3)))
  if n=='fold':
   for j in range(5):fill([(93+12*j,136-j*10),(140+5*j,136-j*3),(162+j*4,147+j*3)],shade(.8-j*.13))
  if n=='ink':
   for j in range(18):stroke([(14+j*7,288+8*sin(j)),(39+j*7,276+9*sin(j))],shade(.45+.4*(j%2)),1+j%3)
  if n=='divide':
   for j in range(12):stroke([(158+j*4,290),(164+j*4,281)],shade(.6),2)
   dot(*mirror(82,103),5)
  if n=='spire':
   for j in range(7):
    x=91+j*11;h=13+((j*17)%43)
    fill([(x,146),(x,146-h),(x+9,146-h),(x+9,146)],shade(.24+.09*j))
    for k in range(int(h/9)):stroke([(x+2,140-k*9),(x+6,140-k*9)],'#15100C',2)
 # Reserve a clear band for the larger motorcycle digits.
 pen.rectangle((56*3,153*3,394*3,272*3),fill='black')
 pen.ellipse((0,625,90,725),fill='black')
 im=canvas.resize((450,450),Image.Resampling.LANCZOS)
 q=ImageDraw.Draw(im)
 im.save(d/(n+'.png'))
 art=ET.Element('PartImage',**full);ambient(art);E(art,'Image',resource=n)
 split=n in ('mint','carbon','apex','ember','branch','divide','spire','ink')
 if split:
  rows=[('hh',137,119,channel if n in ('mint','divide') else 0),('mm',313,119,0 if n in ('mint','divide') else channel)]
  for y in [203,235]:q.ellipse((219,y-6,231,y+6),c)
  im.save(d/(n+'.png'))
 else:rows=[('hh:mm',225,126 if n in ('sprint','noir') else 114,channel if n in ('sprint','hex','trinary') else 0)]
 def clock(parent,data,weight,night,preview=False):
  clk=E(parent,'DigitalClock',**full)
  for fmt,x,size,ch in data:
   if weight=='CONDENSED':
    size=round(size*.80)
    x=225+round((x-225)*.82)
   width=450 if fmt=='hh:mm' else 176
   t=E(clk,'TimeText',**box(x-width//2,124,width,190),format=fmt,align='CENTER')
   ambient(t,80)
   w=weight or ('NORMAL' if n=='noir' or fmt=='mm' else 'BOLD')
   E(t,'Font',family='SYNC_TO_DEVICE',size=str(size),weight='BOLD' if w=='CONDENSED' else w,width='CONDENSED' if w=='CONDENSED' else 'NORMAL',color='#FF995E' if night else f'[CONFIGURATION.ink.{ch}]')
   if preview:q.text((x,219),{'hh':'10','mm':'08','hh:mm':'10:08'}[fmt],c if ch else 'white',font=font(size,w=='BOLD'),anchor='mm')
 # Keep the artwork directly in the selected style for live editor redraws.
 # Motorcycle digits need the center clear, including the split-clock colon.
 g.append(art)
 if split:
  base=im.copy()
  ImageDraw.Draw(base).rectangle((215,191,235,247),'black')
  base.save(d/(n+'.png'))
  visibility=E(g,'Condition')
  E(E(visibility,'Expressions'),'Expression',name='dots'+n).text='[CONFIGURATION.ride] == "FALSE"'
  regularArt=E(visibility,'Compare',expression='dots'+n)
  dots=Image.new('RGBA',(24,60))
  for yy in (14,46):ImageDraw.Draw(dots).ellipse((6,yy-6,18,yy+6),c)
  dots.save(d/('dots_'+n+'.png'))
  part=E(regularArt,'PartImage',**box(213,189,24,60));ambient(part)
  E(part,'Image',resource='dots_'+n)

 for j,w in enumerate([None,'BOLD','LIGHT','CONDENSED']):
  cond,expressions=choices[j]
  key=f'layout{j}_{idx}'
  E(expressions,'Expression',name=key).text=f'[CONFIGURATION.style] == "{idx}"'
  entry=E(cond,'Compare',expression=key)
  dark,day=branch(entry,'afterDark'+key,'[CONFIGURATION.night] == "TRUE" && ([HOUR_0_23] >= 18 || [HOUR_0_23] < 6)')
  for parent,night in [(dark,True),(day,False)]:
   bike,regular=branch(parent,'riding'+key+str(int(night)),'[CONFIGURATION.ride] == "TRUE"')
   clock(bike,[('hh:mm',225,128,channel)],w or 'BOLD',night)
   clock(regular,rows,w,night,not night and j==0)
 for y,val in [(102,'Mon 14'),(342,'71%'),(392,'~38 h')]:q.text((225,y),val,'#CED6DA',font=font(24),anchor='mm')
 if i==0:im.save(d/'preview.png')
 im.resize((128,128)).save(d/('icon_'+n+'.png'))
 if i==9:
  sheet.save('faces.png')
  sheet=Image.new('RGB',(900,1020),'#14171B')
 x,y=i%3*300,(i%9)//3*340
 mask=Image.new('L',im.size);ImageDraw.Draw(mask).ellipse((0,0,449,449),255)
 sheet.paste(im.resize((270,270)),(x+15,y+10),mask.resize((270,270)))
 ImageDraw.Draw(sheet).text((x+150,y+307),n.title(),'white',font=font(22),anchor='mm')
sheet.save('personal.png')
for j,(x,y,title) in enumerate([(225,102,'Date'),(225,342,'Battery'),(112,337,'Left'),(338,337,'Right')]):
 slot=deepcopy(slots[min(j,1)])
 width=180 if j==0 else 108
 slot.attrib.update(box(x-width//2,y-33,width,66))
 slot.set('slotId',str(j+1));slot.set('displayName',label('slot_'+str(j),title+' slot'))
 if j>=2:slot[0].attrib.update(defaultSystemProvider='EMPTY',defaultSystemProviderType='EMPTY')
 slot[1].attrib.update(box(0,0,width,66))
 for layer in slot.iter('Group'):
  layer.attrib.update(box(0,0,width,66))
  layer[1].attrib.update(box(0,0,width,66))
  layer[2].attrib.update(box(0,8,width,50) if layer[2].tag=='PartText' else box(width//2-23,10,46,46))
 scene.append(slot)
info=E(scene,'Group',name='Battery estimate',**full);ambient(info)
on=E(E(info,'BooleanConfiguration',id='estimate'),'BooleanOption',id='TRUE')
charging,remaining=branch(on,'charging','[BATTERY_CHARGING_STATUS]')
for parent,text in [(charging,'Charging'),(remaining,'~%.0f h')]:
 ft=E(E(E(parent,'PartText',**box(135,369,180,46)),'Text',align='CENTER'),'Font',family='SYNC_TO_DEVICE',size='23',color='#B4C3CA')
 if parent==charging:ft.text=text;continue
 tmp=E(ft,'Template');tmp.text=text
 if parent==remaining:E(tmp,'Parameter',expression='[BATTERY_PERCENT] * 0.54')
scene.append(launch)
for e in list(s):
 if e.get('name').endswith('_label') and e.get('name') not in [x.get('displayName') for x in r.iter()]:s.remove(e)
for el,path in [(r,'raw/watchface.xml'),(s,'values/strings.xml')]:
 ET.indent(el,space='  ')
 for t in el.iter('Template'):
  for param in t:param.tail=None
 ET.ElementTree(el).write(p/path,encoding='unicode')
