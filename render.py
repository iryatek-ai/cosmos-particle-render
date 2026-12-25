import numpy as np, cv2 as cv, sys, subprocess as sp
from scipy.spatial import cKDTree
from math import sin,cos,pi
cv.setNumThreads(2)
W=int(sys.argv[1]);H=W*16//9; F=W*1.22
rng=np.random.default_rng(888)
R=rng.random; N=rng.normal
def smooth(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def ramp(a,b):return smooth((t-a)/(b-a))
def rot(p,a,b):
 x,y,z=p.T
 u=x*cos(a)+z*sin(a); v=z*cos(a)-x*sin(a)
 return np.column_stack((u,y*cos(b)-v*sin(b),v*cos(b)+y*sin(b)))
def noise(n):
 return sum(cv.resize(R((i,i),dtype=np.float32),(n,n),interpolation=cv.INTER_CUBIC)*(.73**k) for k,i in enumerate([5,12,24,52,124,290,550]))
def tex(n,cell):
 y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)].astype('f')
 r=np.hypot(x,y);q=noise(n)
 r+=.025*(q-1.6) if cell else 0
 z=np.sqrt(np.clip(1-r*r,0,1))
 edge=np.exp(-abs(r-.943)*65)
 bright=np.clip(.53-.41*x-.52*y+.3*z,0,1.3)
 fil=np.exp(-abs(q-1.63)*9)
 inside=(r<.95)
 if cell:
  v=(.22+q*.17+fil*.36+z*.15)*inside
  rgb=v[...,None]*[52,88,212]+(edge+np.exp(-abs(r-.89)*40)*.3)[...,None]*[135,175,250]
  nucleus=np.hypot(x+.1,y-.03)+.042*(q-1.6)
  rgb=rgb*np.clip(nucleus[...,None]*3,.13,1)+np.exp(-abs(nucleus-.29)*40)[...,None]*[59,55,120]
 else:
  rgb=(inside*(.16+.42*(1-z)+fil*.66)+edge*1.9)[...,None]*[104,171,240]
  rgb+=(inside*fil**4)[...,None]*[166,125,70]
 rgb*=bright[...,None]
 for a,b in rng.integers(0,n,(n*5,2)):
  if inside[a,b]:rgb[a,b]+=R()**3*240
 return np.clip(rgb,0,255).astype('uint8')
cells=[tex(560,True) for _ in range(4)]
bubble=tex(1100,False)
earth=cv.imread('earth.jpg'); clouds=cv.imread('clouds.png',-1)[:,:,-1]
earth=cv.addWeighted(earth,1.03,cv.cvtColor(cv.resize(clouds,(2048,1024)),cv.COLOR_GRAY2BGR),.39,0)
dust=N(size=(28000,3)).astype('f')*[6,9,5]
stars=N(size=(65000,3)).astype('f')*[5,7,5]
power=(R(len(stars))**6*205+22).astype('f')
def project(p,d):
 x,y,z=p.T;z=z+d
 sc=F/np.maximum(.05,z)
 return W*.5+x*sc,H*.435+y*sc,sc
def dots(p,d,color,amp=1,wide=0):
 u,v,s=project(p,d)
 ok=(s<F*10)&(u>0)&(u<W-1)&(v>0)&(v<H-1)
 u=u[ok].astype('f');v=v[ok].astype('f')
 i=np.minimum(W-2,u.astype("i"));j=np.minimum(H-2,v.astype("i"));a=u-i;b=v-j
 lum=np.zeros((H,W),np.float32)
 gain=power[:len(p)][ok]*amp*(W/540)**.74
 for dx,dy,w in [(0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)]:
  np.add.at(lum,(j+dy,i+dx),gain*w)
 if wide:lum=cv.GaussianBlur(lum,(0,0),wide*W/600)
 l=cv.convertScaleAbs(lum)
 cv.add(im,cv.merge([cv.multiply(l,float(c)) for c in color]),im)
def stamp(pic,x,y,r,gain=1,angle=0):
 r=int(r);x=int(x);y=int(y)
 l=max(0,x-r);u=max(0,y-r);h=min(H,y+r);w=min(W,x+r)
 if l>=w or u>=h:return
 m=cv.getRotationMatrix2D((pic.shape[1]/2,pic.shape[0]/2),angle,2*r/pic.shape[1])
 m[:,2]+=[x-l-pic.shape[1]/2,y-u-pic.shape[0]/2]
 dst=im[u:h,l:w]
 tile=cv.warpAffine(pic,m,(w-l,h-u))
 cv.addWeighted(dst,1,tile,gain,0,dst)
def glow(x,y,r,c,k=1):
 stamp(halo,x,y,r,k) if c==0 else stamp(blue,x,y,r,k)
a,b=np.mgrid[-1:1:600j,-1:1:600j]
g=np.exp(-6*(a*a+b*b))*.49+np.exp(-53*(a*a+b*b))*.65+np.exp(-600*(a*a+b*b))*1.6
halo=np.clip(g[...,None]*[105,198,255],0,255).astype('uint8')
blue=np.clip(g[...,None]*[255,157,92],0,255).astype('uint8')
def sphere(cx,cy,r,world):
 l=max(0,int(cx-r));u=max(0,int(cy-r));w=min(W,int(cx+r)+1);h=min(H,int(cy+r)+1)
 if w<=l or h<=u:return
 x=(np.arange(l,w,dtype='f')[None,:]-cx)/r;y=(np.arange(u,h,dtype='f')[:,None]-cy)/r
 rr=x*x+y*y;z=np.sqrt(np.maximum(0,1-rr))
 light=np.maximum(0,.52*z-.68*x-.41*y)
 if world:
  lon=(np.arctan2(x,z)/np.pi*.5+.53+(t-21)*.021)*2048
  lat=(np.arcsin(np.clip(np.broadcast_to(y,rr.shape),-1,1))/np.pi+.5)*1023
  surf=cv.remap(earth,lon.astype('f'),lat.astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP).astype('f')
  surf*= (.074+light*1.02)[...,None]
  surf+=((1-z)**3*(.25+light))[...,None]*np.array([320,205,85],'f')
 else:
  q=cv.remap(solar,((x+z*.13+t*.025)*512).astype('f'),((y+z*.14)*512).astype('f'),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
  surf=(q*(.7+z*.6))[...,None]*np.array([66,185,304],'f')
 dst=im[u:h,l:w];cv.copyTo(np.clip(surf,0,255).astype('uint8'),(rr<1).astype('uint8'),dst)
solar=noise(1024)*.54
def spiral(n):
 r=R(n)**1.18*2.7
 a=r*1.94+rng.integers(0,4,n)*pi/2+N(size=n)*(.13+.047*r)
 return np.column_stack((r*np.cos(a),r*np.sin(a),N(size=n)*(.046+.075*np.exp(-r*4)))).astype('f')
gal=spiral(64000);gal2=spiral(52000)
def galaxy(d,k):
 for pts,col,w in [(gal,(1,.56,.47),1),(gal2,(.5,.67,1),.7)]:
  p=rot(pts,.06*sin(t*.4),0)
  a=.23*t+k
  x,y,z=p.T
  p=rot(np.column_stack((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)),.24,.96-.5*ramp(31,40))
  dots(p,d,col,3.1*w)
  dots(p,d,col,2.4*w,1.3)
 glow(W*.5,H*.435,F/d*.73,0,.91)
nodes=N(size=(570,3))*[2.2,2.7,1.8]
links=[]
for i,row in enumerate(cKDTree(nodes).query(nodes,k=5)[1]):
 for j in row[1:]:
  if j<i:
   s=np.linspace(0,1,55)[:,None]
   links.extend(nodes[i]*(1-s)+nodes[j]*s+np.sin(pi*s)*N(size=3)*.06+N(size=(55,3))*.014)
links=np.array(links[:64500],'f')
brain=links.copy()
brain/=np.sqrt(1+(brain**2).sum(1,keepdims=True)*.27)
brain[:,0]+=.16*np.tanh(brain[:,0]*8)
brain[:,1]*=.87
brain[:,2]*=1.25
def net(d,q):
 p=rot(links*(1-q)+brain*q,t*.127,.31*sin(t*.4))
 dots(p,d,(1,.69,.52),2.1)
 dots(p[::3],d,(.74,.44,.28),2.6,1.5)
 x,y,s=project(p[::165],d)
 for i,(a,b,c) in enumerate(zip(x,y,s)):
  if c<F*3 and 0<a<W and 0<b<H:glow(a,b,min(W*.1,c*.19),i%3,.53+.4*sin(i+t*2))
shells=R((700,3))*[19,33,19]-[9.5,16.5,8]
shells=shells[np.linalg.norm(shells,axis=1)>2.1];shells[0]=0
sizes=R(len(shells))*.5+.18;sizes[0]=1
skin=np.array([[(i+.5*(j%2))*1.81,j*1.57,.14*sin(j+i)] for i in range(-19,20) for j in range(-32,33)])
skin+=N(size=skin.shape)*.045
skin[len(skin)//2]=0
def swarm(skinmode,d):
 p=skin if skinmode else shells
 p=rot(p,.12*sin(t*.7) if skinmode else (t-83)*.056,.065*cos(t*.62))
 x,y,s=project(p,d)
 for i in np.argsort(s):
  if s[i]>F*3:continue
  r=s[i]*(.97 if skinmode else sizes[i])
  if r<2 or x[i]+r<0 or x[i]-r>W or y[i]+r<0 or y[i]-r>H:continue
  if skinmode:stamp(cells[i%4],x[i],y[i],r,1 if i==len(p)//2 else .59,i*79+t*2)
  else:stamp(bubble,x[i],y[i],r,.85 if not i else .56,i*35+t*3)
def person():
 parts=[((0,-.87,0),(.125,.16,.13)),((0,-.46,0),(.235,.33,.13)),((0,-.16,0),(.18,.22,.115)),((0,.01,0),(.205,.14,.133)),((0,-.70,0),(.085,.12,.08))]
 for k in [-1,1]:
  for a,b,r in [((.18,-.63,0),(.39,-.31,.04),.073),((.39,-.31,.04),(.56,-.07,-.04),.054),((.56,-.07,-.04),(.62,.016,-.05),.04),((.105,.01,0),(.16,.47,0),.108),((.16,.47,0),(.22,.91,.025),.078),((.22,.91,.025),(.26,.975,-.095),.064)]:
   for j in range(9):
    u=j/8
    parts.append((((1-u)*np.array(a)+u*np.array(b))*[k,1,1],np.ones(3)*r*(1-.35*u)))
 pts=[]
 for c,r in parts:
  v=N(size=(int(32500*r[0]**1.6),3))
  pts.extend(c+v/np.linalg.norm(v,axis=1)[:,None]*r)
 return np.array(pts,'f')
human=person()
def render(time):
 global im,t
 t=time
 im=np.zeros((H,W,3),np.uint8);im[:]=[16,5,3]
 if t<9.5:
  swarm(True,2.65*np.exp(.037*t*t))
  if t>7:im=cv.convertScaleAbs(im,alpha=1-ramp(7,9.5))
 if 7<t<19:
  d=.28*np.exp(.5*(t-7))
  p=rot(human,.5*sin((t-11)*.64),.21)
  p[:,1]+=.42*(1-ramp(7,11))
  dots(p,d,(.62,.82,1),3.3*ramp(7,9.5))
  glow(W*.5,H*.435-.43*F/d,W*.72,1,.23*ramp(7,10)*(1-ramp(15,18)))
 if t>13:
  dots(stars,2+(t-13)*.28,(1,.85,.82),.78*ramp(13,17))
  dots(rot(dust,.015*t,.1),4+(t%100)*.014,(1,.76,.61),.65*ramp(13,17))
 if 16<t<31:
  r=W*(.351+1.6*(1-ramp(16,22)))*np.exp(-.32*max(0,t-22)**1.72)
  cx=W*.5+W*.32*ramp(23,27)*cos((t-26)*1.3);cy=H*.43+H*.09*sin((t-25)*1.3)*ramp(23,27)
  if t<27:
   old=im.copy() if t<19 else None
   glow(cx,cy,r*1.8,1,.83)
   sphere(cx,cy,r,True)
   if old is not None:im=cv.addWeighted(old,1-ramp(16,19),im,ramp(16,19),0)
  if t>24:
   q=ramp(24,28)*(1-ramp(28,31))
   for j in range(1,8):
    a=F*j*.119*(1-.66*ramp(25,30))
    cv.ellipse(im,(W//2,int(H*.435)),(int(a),int(a*.38)),-18,0,360,(int(90*q),int(69*q),int(46*q)),1,cv.LINE_AA)
    v=t*1.4/j+j*7
    glow(W*.5+a*(.951*cos(v)+.117*sin(v)),H*.435+a*(-.309*cos(v)+.361*sin(v)),W*.026,1,q)
   glow(W*.5,H*.435,W*.7,0,1.6*q)
   if q>.01:sphere(W*.5,H*.435,W*.091*q,False)
 if 29<t<45:
  old=im.copy()
  galaxy(.58*np.exp(.225*(t-29)),0)
  k=ramp(29,31)*(1-ramp(40,45));im=cv.addWeighted(old,1-k,im,k,0)
 if 39<t<81:
  old=im.copy()
  d=1.8+9*ramp(40,52)-6*ramp(52,57)+2*ramp(59,64)-6.4*ramp(64,71)+12*ramp(71,79)
  net(d,ramp(50,55)*(1-ramp(61,67)))
  k=ramp(39,44)*(1-ramp(77,81));im=cv.addWeighted(old,1-k,im,k,0)
 if 74<t<85:
  glow(W*.5,H*.435,W*(.4+3*ramp(74,80)),0,2.6*ramp(74,79)*(1-ramp(79,85)))
 if t>79:
  d=.64+2.5*ramp(79,84)+11*ramp(85,92)-10*ramp(92,95)+12*ramp(95,100)
  prior=im.copy()
  swarm(False,d)
  glow(W*.5,H*.435,F/d*.86,0,.37)
  im=cv.addWeighted(prior,1-ramp(79,81),im,ramp(79,81),0)
 small=cv.resize(im,(W//4,H//4),interpolation=cv.INTER_AREA)
 bloom=cv.addWeighted(cv.GaussianBlur(small,(9,9),2),.34,cv.GaussianBlur(small,(31,31),10),.57,0)
 return cv.addWeighted(im,.91,cv.resize(bloom,(W,H)),1.,0)
if sys.argv[2]=='test':
 samples=[11,22,35,48,55,95]
 sheet=np.vstack([np.hstack([render(t) for t in samples[j:j+6]]) for j in range(0,6,6)])
 print(human.shape,clouds.mean());cv.imwrite('sheet.jpg',cv.resize(sheet,(1512,448),interpolation=cv.INTER_AREA))
else:
 i=int(sys.argv[2])
 out=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-pix_fmt','yuv420p','-preset','veryfast','-crf','14',f'part{i}.mp4'],stdin=sp.PIPE)
 for f in range(i*375,min((i+1)*375,2999)):
  out.stdin.write(render(f/30).tobytes())
 out.stdin.close();sys.exit(out.wait())

