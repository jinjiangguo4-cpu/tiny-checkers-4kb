# Tiny checkers engine: 8x8 English draughts, alpha-beta, fixed depth 7, deterministic.
# Board: 32 dark squares. Pieces 1/-1 men, 2/-2 kings. Black moves down (+row).
# Men capture backwards; promotion crowns and ends the jump (US rules).
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
R=[(s//4,2*(s%4)+(1 if s//4%2==0 else 0)) for s in range(32)]
def Q(r,c): return r*4+c//2 if 0<=r<8 and 0<=c<8 and (r+c)%2 else -1
S=[];J=[]
for s in range(32):
 r,c=R[s];a=[];b=[]
 for dr,dc in D:
  t=Q(r+dr,c+dc)
  if t>=0:a.append((t,dr))
  m=Q(r+dr,c+dc);u=Q(r+2*dr,c+2*dc)
  if m>=0 and u>=0:b.append((u,m,dr))
 S.append(a);J.append(b)
def j(b,s,w,p,o):
 q=b[s];k=abs(q)==2;f=0
 for t,m,dr in J[s]:
  if b[t]==0 and b[m]*w<0:
   f=1;v=b[m];b[m]=0;b[s]=0;b[t]=q
   if not k and((w==1 and t>=28)or(w==-1 and t<4)):
    b[t]=w*2;o.append(p+[t]);b[t]=0
   else:j(b,t,w,p+[t],o);b[t]=0
   b[s]=q;b[m]=v
 if not f and len(p)>1:o.append(p)
def G(b,w):
 c=[]
 for s,p in enumerate(b):
  if p*w>0:j(b,s,w,[s],c)
 if c:c.sort(key=lambda m:(-len(m),m));return c
 m=[]
 for s,p in enumerate(b):
  if p*w>0:
   for t,dr in S[s]:
    if b[t]==0 and(abs(p)==2 or dr==w):m.append([s,t])
 m.sort();return m
def A(b,v,w):
 n=b[:];p=n[v[0]];n[v[0]]=0
 for a,t in zip(v,v[1:]):
  r1,c1=R[a];r2,c2=R[t]
  if abs(r2-r1)==2:n[Q((r1+r2)//2,(c1+c2)//2)]=0
 l=v[-1];r,_=R[l]
 if abs(p)==1 and((w==1 and r==7)or(w==-1 and r==0)):p=w*2
 n[l]=p;return n
V=[0,1,2,3,4,5,6,10]
def E(b,w):
 s=0
 for x,p in enumerate(b):
  if p:
   r,c=R[x]
   if p==1:s+=100+V[r]*3+(4 if 2<=c<=5 else 0)
   elif p==2:s+=280+(4 if 2<=c<=5 else 0)
   elif p==-1:s-=100+V[7-r]*3+(4 if 2<=c<=5 else 0)
   else:s-=280+(4 if 2<=c<=5 else 0)
 if b[28] or b[29] or b[30] or b[31]:s+=6
 if b[0] or b[1] or b[2] or b[3]:s-=6
 return s*w
def Z(b,w,a,e):
 s=E(b,w)
 if s>=e:return e
 if s>a:a=s
 for v in G(b,w):
  if abs(R[v[1]][0]-R[v[0]][0])<2:continue
  x=-Z(A(b,v,w),-w,-e,-a)
  if x>=e:return e
  if x>a:a=x
 return a
def N(b,w,d,a,e):
 if d==0:return Z(b,w,a,e)
 m=G(b,w)
 if not m:return-100000-d
 B=-10**9
 for v in m:
  x=-N(A(b,v,w),-w,d-1,-e,-a)
  if x>B:B=x
  if B>a:a=B
  if a>=e:break
 return B
def choose_move(b,w,d=7):
 m=G(b,w)
 if not m:return None
 if len(m)==1:return m[0]
 B=-10**9;z=None;a=-10**9
 for v in m:
  x=-N(A(b,v,w),-w,d-1,-10**9,-a)
  if x>B:B=x;z=v
  if B>a:a=B
 return z
def start_board():
 b=[0]*32
 for s in range(12):b[s]=1
 for s in range(20,32):b[s]=-1
 return b
def sq_name(s):
 r,c=R[s];return chr(97+c)+str(8-r)
def move_str(v):return "".join(sq_name(s) for s in v)

import json,os,urllib.request
U=os.environ["MAKEFUN_ENV_URL"]
def P(p,b):
 q=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 return json.loads(urllib.request.urlopen(q).read())
def ES(n):
 return (7-(int(n[1])-1))*4+(ord(n[0])-97)//2
def BLD(pos):
 f=pos.split();b=[0]*32
 for i,ch in enumerate(f[0]):
  b[(7-i//4)*4+i%4]={"b":-1,"B":-2,"w":1,"W":2}.get(ch,0)
 return b,(1 if f[1]=="w" else -1)
def MV(b,w,legal):
 if len(legal)==1:return legal[0]
 B=-10**9;z=legal[0];a=-10**9
 for m in legal:
  v=[ES(m[i:i+2]) for i in range(0,len(m),2)]
  x=-N(A(b,v,w),-w,6,-10**9,-a)
  if x>B:B=x;z=m
  if B>a:a=B
 return z
while True:
 g=P("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b,w=BLD(g["position"])
  g=P("/move",{"game":g["game"],"move":MV(b,w,g["legal_moves"])})
