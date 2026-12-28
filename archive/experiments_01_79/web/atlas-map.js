'use strict'
// Geographic relief is sampled from the offline DEM. Decorative vegetation is procedural.
const AtlasMap=(()=>{
const TAU=Math.PI*2
const css=['#ffbf6a','#80d7fe','#a2f5c2','#f9a5ae']
const clamp=(v,l,h)=>Math.max(l,Math.min(v,h))
const hash=(x,y,n=0)=>{let v=Math.imul(x+158,n+1348791)^Math.imul(y+32,4589477);v=Math.imul(v^(v>>>15),0x45d9f3b);return ((v^(v>>>13))>>>0)/4294967296}
const mix=(a,b,t)=>a.map((v,k)=>v*(1-t)+b[k]*t)
function paint(c,fill,line,width=1){
 if(fill){c.fillStyle=fill;c.fill()}
 if(line){c.lineWidth=width;c.strokeStyle=line;c.stroke()}
}
function poly(c,p,fill,line,width){
 c.beginPath();c.moveTo(p[0],p[1])
 for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1])
 c.closePath();paint(c,fill,line,width)
}
function box(c,x,y,w,h,r,fill,line,width){
 c.beginPath();c.roundRect(x,y,w,h,r);paint(c,fill,line,width)
}
function circle(c,x,y,r,fill,line,width){
 c.beginPath();c.arc(x,y,r,0,TAU);paint(c,fill,line,width)
}
function path(rows,closed=true){
 const p=new Path2D()
 for(const row of rows){
  p.moveTo(row[0],row[1])
  for(let i=2;i<row.length;i+=2)p.lineTo(row[i],row[i+1])
  if(closed)p.closePath()
 }
 return p
}
function text(c,s,x,y,color,font='12px Segoe UI',align='center',outline=null){
 c.textAlign=align;c.textBaseline='middle';c.font=font
 if(outline){c.strokeStyle=outline;c.lineWidth=3.6;c.lineJoin='round';c.strokeText(s,x,y)}
 c.fillStyle=color;c.fillText(s,x,y)
}
function tree(c,x,y,q,frost){
 c.save();c.translate(x,y);c.scale(q,q)
 c.beginPath();c.ellipse(2,0,4.7,1.3,0,0,TAU);paint(c,'#222f2645')
 poly(c,[-3.4,0,-1.7,-3,-3,-3,-1.2,-6,-2.1,-6,0,-11,2.4,-5.7,1.6,-5.7,3.3,-2.5,2,-2.5,3.7,0],frost?'#638889':'#234f40')
 poly(c,[-3.4,0,-1.7,-3,-3,-3,-1.2,-6,-2,-6,0,-11,.4,-.8],frost?'#c5dad1':'#70955d')
 c.restore()
}
function peak(c,x,y,size,ice){
 c.save();c.translate(x,y);c.scale(size,size)
 poly(c,[-10,1,0,-13,10,1,0,3],'#6b7366','#434f4d66',.5)
 poly(c,[-10,1,0,-13,-2,-4,0,-2,-3,2],ice?'#d4d8c4':'#c3ae7c')
 poly(c,[0,-13,10,1,5,0,1,-7],ice?'#71878c':'#807156')
 if(ice)poly(c,[-5,-6,0,-13,4,-7,1,-8,0,-5,-2,-8],'#f4f3df')
 c.restore()
}
function relief(grid){
 const raw=atob(grid.height)
 const {nx,ny}=grid
 const values=new Int16Array(nx*ny)
 for(let i=0;i<values.length;i++)values[i]=raw.charCodeAt(2*i)+256*raw.charCodeAt(2*i+1)
 const img=document.createElement('canvas');img.width=nx;img.height=ny
 const ctx=img.getContext('2d'),buf=ctx.createImageData(nx,ny)
 let a=buf.data
 for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){
  const i=x+y*nx,h=clamp(values[i],0,4200)
  const south=Math.hypot(grid.left+x*10,grid.top+y*10)
  const n=Math.sin(x*.078+y*.063)+.45*Math.sin(x*.23-y*.14)+.3*Math.cos(.32*y)
  const warm=clamp((south-3690+n*310)/1400,0,1)
  const ice=clamp((2510-south+n*190)/1100,0,1)
  let rgb=mix([68,118,92],[190,163,91],warm)
  rgb=mix(rgb,[158,193,179],ice)
  rgb=mix(rgb,[150,144,105],clamp((h-270)/600,0,1))
  rgb=mix(rgb,[213,219,207],clamp((h-1050)/1350,0,1))
  const slope=clamp(((values[i+1]||0)+(values[i+nx]||0)-(values[i-nx]||0)-(values[i-1]||0))*.102,-50,50)
  const delta=slope+(hash(x,y)-.5)*15+5*n
  for(let k=0;k<3;k++)a[i*4+k]=rgb[k]+delta
  a[i*4+3]=255
 }
 ctx.putImageData(buf,0,0)
 return {img,at:(x,y)=>values[Math.round((x-grid.left)/10)+nx*Math.round((y-grid.top)/10)]||0}
}
function house(c,x,y,s,shade){
 c.save();c.translate(x,y);c.scale(s,s)
 poly(c,[-5,-4,0,-7,6,-3,6,2,0,5,-5,2],'#eed4a1','#253a38',.8)
 poly(c,[0,-1,6,-4,6,2,0,5],'#997c58')
 poly(c,[-7,-3,-3,-10,2,-7,1,1],shade,'#36433f',.7)
 poly(c,[1,1,2,-7,7,-4],'#715047','#36433f',.65)
 c.fillStyle='#594432';c.fillRect(-3,0,1.6,3)
 c.restore()
}
function village(c,x,y,color,level,focus){
 c.save();c.translate(x,y)
 c.beginPath();c.ellipse(0,6,26,10,0,0,TAU);paint(c,'#112d2bbc',color,focus?2.3:1.2)
 c.beginPath();c.ellipse(0,3,23,9,0,0,TAU);paint(c,'#839257')
 tree(c,-17,1,1.15,false);tree(c,16,-2,1.3,false)
 house(c,-8,-4,1.12,'#ba6140');house(c,5,-6,1.42,color)
 house(c,-1,2,1,'#b9553c')
 if(level>=1)house(c,13,3,.75,'#68bdab')
 if(level>=2)house(c,-14,4,.72,'#daa352')
 if(level>=3){c.fillStyle='#ded9b6';c.fillRect(15,-19,2,15);circle(c,16,-19,2.5,color)}
 c.strokeStyle='#213934';c.lineWidth=2;c.beginPath();c.moveTo(6,-15);c.lineTo(6,-34);c.stroke()
 poly(c,[6,-34,23,-31,17,-28,23,-25,6,-24],color,'#1c3734',1)
 c.restore()
}
function settlement(c,m,time,color){
 const [farms,shops,grids]=m.town.build
 if(farms){
  for(let n=0;n<farms;n++){
   c.save();c.translate(-39-n*9,-3+n*5)
   poly(c,[-12,0,1,-7,14,0,1,7],'#ad7438','#503e20')
   for(let j=0;j<4;j++){
    c.beginPath();c.moveTo(-9+j*3,-1.5*j);c.lineTo(1+j*3,5-1.5*j);paint(c,null,'#f1cb62',1.8)
   }
   c.restore()
  }
 }
 if(shops){
  house(c,30,1,1.3,'#da8757')
  c.fillStyle='#774b37';c.fillRect(33,-17,4,11)
  for(let j=0;j<3;j++){
   const k=((time/2700)+j/3)%1
   circle(c,35+5*k,-17-16*k,1.4+2*k,'rgba(249,231,184,'+(.78-.76*k)+')')
  }
 }
 if(grids){
  c.save();c.translate(shops?46:32,-3)
  poly(c,[-2,4,0,-18,2,4],'#eee5c7','#33554a')
  c.translate(0,-18);c.rotate(time/1300)
  for(let n=0;n<3;n++){poly(c,[-1,0,0,-12,2,-4,1,0],'#fff4d9','#4f695a',.6);c.rotate(TAU/3)}
  circle(c,0,0,2,'#fdac59');c.restore()
 }
 if(m.action.event){
  for(let n=0;n<3;n++){
   const phase=(time/2000+n*.33+m.i*.25)%1
   c.save();c.translate(-29+n*28,-46-n%2*9);c.globalAlpha=.95*(1-phase)
   for(let k=0;k<8;k++){c.rotate(TAU/8);circle(c,0,1+phase*18,1.4,n%2?'#ffe891':color)}
   c.restore()
  }
 }
 const label=m.civic||m.identity|| (m.action.event?({K:'Концерт',R:'Регата',L:'Фонари',S:'Звёзды',P:'Сад',M:'Тихий вечер'})[m.action.event[0]]:
 ({B:'Стройка',A:'Наука',L:'Учёба',V:'Поездка',G:'Подарок',F:'Выставка',H:'Отдых'})[m.activity.act]||'Отмена')
 c.font='600 11px Segoe UI'
 const tw=c.measureText(label).width+18
 box(c,-tw/2,43,tw,18,6,'#11282ceb')
 text(c,label,0,52,color,'600 11px Segoe UI')
}

class AtlasMap{
 constructor(canvas,g,towns,select){
  this.canvas=canvas;this.cx=canvas.getContext('2d');this.towns=towns;this.select=select
  this.base=document.createElement('canvas')
  this.land=path(g.land);this.focus=path(g.countries);this.regions=path(g.regions,false)
  this.lakes=path(g.lakes);this.rivers=path(g.rivers,false);this.dem=relief(g.grid)
  this.layer='terrain';this.hits=[];this.x=-2850;this.y=2680;this.zoom=.29
  this.mode='group';this.sel=2;this.hover=null;this.pointers=new Map()
  this.events()
  this.ob=new ResizeObserver(()=>this.resize());this.ob.observe(canvas)
  this.resize()
 }
 resize(){
  this.w=this.canvas.clientWidth;this.h=this.canvas.clientHeight;this.d=Math.min(2,window.devicePixelRatio||1)
  for(const z of [this.canvas,this.base]){z.width=this.w*this.d;z.height=this.h*this.d}
  if(this.game&&this.mode)this.fit(this.mode)
  this.dirty=true
 }
 set(game,day,sel,city){
  if(this.game!==game){this.game=game;this.dirty=true}
  this.day=day;this.sel=sel;this.city=city
 }
 fit(mode='group'){
  this.mode=mode
  const p=mode==='all'?[{x:-4650,y:670},{x:3770,y:5320}]:this.game.homes.map(i=>this.towns[i])
  const xs=p.map(a=>a.x),ys=p.map(a=>a.y),l=Math.min(...xs),r=Math.max(...xs),t=Math.min(...ys),b=Math.max(...ys)
  this.x=(l+r)/2;this.y=(t+b)/2
  this.zoom=Math.min(1.7,Math.max(145,this.w-(mode==='all'?22:this.w<600?166:248))/Math.max(80,r-l),
    Math.max(100,this.h-(mode==='all'?92:this.h<500?188:239))/Math.max(80,b-t))
  this.y-=(this.w<600?1:6)/this.zoom;this.dirty=true
 }
 center(t){
  this.mode=null;this.x=t.x;this.y=t.y;this.zoom=Math.max(.56,this.zoom);this.dirty=true
 }
 point(t){return [(t.x-this.x)*this.zoom+this.w/2,(t.y-this.y)*this.zoom+this.h/2]}
 scale(v,x=this.w/2,y=this.h/2){
  this.mode=null
  const old=this.zoom
  this.zoom=clamp(old*v,Math.min(.045,this.w/10000),3.2)
  this.x+=(x-this.w/2)*(1/old-1/this.zoom)
  this.y+=(y-this.h/2)*(1/old-1/this.zoom)
  this.dirty=true
 }
 events(){
  const el=this.canvas,p=this.pointers
  const local=e=>{const r=el.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
  const between=()=>{const [a,b]=p.values();return Math.hypot(a[0]-b[0],a[1]-b[1])}
  const hit=([x,y])=>this.hits.find(z=>Math.abs(z.x-x)<z.w&&Math.abs(z.y-y)<z.h)
  el.onwheel=e=>{e.preventDefault();this.scale(Math.exp(-clamp(e.deltaY,-140,140)*.0028),...local(e))}
  el.onpointerdown=e=>{
   el.setPointerCapture(e.pointerId);this.start=local(e);p.set(e.pointerId,this.start)
   this.moved=p.size!==1;this.hover=null
  }
  el.onpointermove=e=>{
   const [x,y]=local(e),q=p.get(e.pointerId)
   if(!q){this.hover=hit([x,y]);el.style.cursor=this.hover?'pointer':'grab';return}
   if(Math.hypot(x-this.start[0],y-this.start[1])>5)this.moved=true
   if(p.size===2){
    const was=between();p.set(e.pointerId,[x,y]);if(was>0)this.scale(between()/was)
   }else{
    this.mode=null;this.x-=(x-q[0])/this.zoom;this.y-=(y-q[1])/this.zoom
    p.set(e.pointerId,[x,y]);this.dirty=true
   }
   this.x=clamp(this.x,-4700,3750);this.y=clamp(this.y,700,5350)
  }
  el.onpointerleave=()=>{this.hover=null}
  el.onpointercancel=e=>p.delete(e.pointerId)
  el.onpointerup=e=>{
   p.delete(e.pointerId)
   if(!this.moved&&!p.size){const town=hit(local(e));if(town)this.select(town.id)}
  }
 }
 background(){
  const c=this.base.getContext('2d'),z=this.zoom,W=this.w,H=this.h
  c.setTransform(this.d,0,0,this.d,0,0)
  c.fillStyle='#153e50';c.fillRect(0,0,W,H)
  const left=this.x-W/(2*z),top=this.y-H/(2*z)
  c.save();c.scale(z,z);c.translate(-left,-top)
  c.lineJoin='round';c.lineCap='round'
  const outline=(line,w,color)=>{c.lineWidth=w/z;c.strokeStyle=color;c.stroke(line)}
  for(let i=0;i<60;i++){
   c.beginPath();c.arc(0,0,500+i*130,0,TAU);paint(c,null,'#bfdbdb12',.8/z)
  }
  outline(this.land,24,'#478e9d45');outline(this.land,11,'#57b0ba50');outline(this.land,4,'#a8cdba90')
  c.save();c.clip(this.land,'evenodd');c.fillStyle='#68775d';c.fillRect(left,top,W/z,H/z)
  c.drawImage(this.dem.img,-5405,395,10010,6010)
  const size=z<.15?76:z<.29?41:z<.57?27:z<1.1?16:9
  const dx=Math.sqrt(3)*size,dy=size*1.5
  const grid=new Path2D()
  for(let j=Math.floor(top/dy)-1;j<=Math.ceil((top+H/z)/dy)+1;j++){
   for(let i=Math.floor(left/dx)-1;i<=Math.ceil((left+W/z)/dx)+1;i++){
    const x=(i+.5*(j&1))*dx,y=j*dy
    const a=hash(i,j),b=hash(i,j,7),height=this.dem.at(x,y)
    const coords=[x,y-size,x+dx/2,y-size/2,x+dx/2,y+size/2,x,y+size,x-dx/2,y+size/2,x-dx/2,y-size/2]
    grid.moveTo(x,y-size)
    for(let k=2;k<8;k+=2)grid.lineTo(coords[k],coords[k+1])
    poly(c,coords,a>.52?'rgba(246,231,163,'+(a-.5)*.24+')':'rgba(13,36,31,'+(.51-a)*.22+')')
    if(z*size<5)continue
    const climate=Math.hypot(x,y)
    if(height>540&&b>.14){
     const u=size/13
     peak(c,x+3*u,y+2*u,u*(.65+a*.6),height>970)
     if(a>.3)peak(c,x-4*u,y+4*u,.65*u,height>1300)
    }else if(climate<4560&&climate>2250&&b>.38&&height>0){
     for(let k=0;k<2+Math.floor(a*4);k++)tree(c,x+(hash(i,j,130+k)-.5)*size*1.2,y+(hash(j,i,670+k)-.25)*size,size/18*(.55+hash(i,j,k+43)*.65),climate<2870)
    }else if(climate>4400&&height>=0&&b>.66){
     for(let k=0;k<3;k++){
      c.beginPath();c.moveTo(x-size*.32,y+k*size*.14);c.lineTo(x+size*.22,y+(k-1)*size*.14)
      paint(c,null,'#e1cd8a62',.9/z)
     }
    }
   }
  }
  outline(grid,.52,'#172d2948')
  c.fillStyle='#222e374a'
  const dim=new Path2D(this.focus);dim.rect(left-1,top-1,W/z+2,H/z+2)
  c.fill(dim,'evenodd')
  outline(this.focus,1.3,'#e8d9ae8c')
  c.setLineDash([3/z,3/z]);outline(this.regions,.85,'#fcf5c955');c.setLineDash([])
  outline(this.rivers,Math.min(4,1+z*2),'#25495f99')
  outline(this.rivers,Math.min(3,.5+z*2),'#85c4c6')
  c.fillStyle='#2e778a';c.fill(this.lakes,'evenodd');outline(this.lakes,.7,'#aad2c7c9')
  c.restore();c.restore()
  if(this.layer==='population'){
   c.fillStyle='#091e2faf';c.fillRect(0,0,W,H)
  }
  const shade=c.createRadialGradient(W/2,H/2,Math.min(W,H)*.17,W/2,H/2,Math.hypot(W,H)*.54)
  shade.addColorStop(0,'#071e1c00');shade.addColorStop(1,'#071c266e')
  c.fillStyle=shade;c.fillRect(0,0,W,H)
  this.dirty=false
 }
 draw(time,progress){
  if(!this.game||!this.day||!this.w||!this.h)return
  if(this.dirty)this.background()
  const c=this.cx,w=this.w,h=this.h,z=this.zoom,game=this.game,d=this.day,homes=game.homes
  c.setTransform(this.d,0,0,this.d,0,0);c.drawImage(this.base,0,0,w,h)
  const centers=homes.map(i=>this.point(this.towns[i]))
  const mini=this.w<600
  const shown=centers.map(([x,y])=>[x,y])
  // Separate nearby markers without moving the geographic endpoints.
  for(let n=0;n<10;n++)for(let i=0;i<4;i++)for(let j=i+1;j<4;j++){
   const a=shown[i],b=shown[j],dx=b[0]-a[0],dy=b[1]-a[1]
   if(Math.abs(dx)<(mini?108:144)&&Math.abs(dy)<(mini?61:84)){
    const dif=(dy<0?-1:1)*((mini?63:86)-Math.abs(dy))*.5
    a[1]-=dif;b[1]+=dif
   }
  }
  const taken=shown.map(([x,y])=>[x,y-6,mini?63:83,mini?34:49])
  const clear=(x,y,r,v)=>!taken.some(([a,b,l,m])=>Math.abs(a-x)<l+r&&Math.abs(b-y)<m+v)
  taken.push([45,h-25,62,27],[w-110,h-38,110,37],[w-40,h-115,38,53],[107,36,142,36],[w-160,35,160,40])
  for(const f of d.cargo){
   const route=game.paths.find(v=>v.src===f.src&&v.dst===f.dst)
   const a=centers[f.src],b=centers[f.dst],mid=this.point(this.towns[route.via])
   for(let n=1;n<30;n++){
    const t=n/30,k=Math.sin(Math.PI*t)*.088
    if(f.route){
     const u=n<=15?a:mid,v=n<=15?mid:b,s=n<=15?t*2:t*2-1
     taken.push([u[0]+s*(v[0]-u[0]),u[1]+s*(v[1]-u[1]),9,8])
    }else taken.push([a[0]+(b[0]-a[0])*t+(a[1]-b[1])*k,a[1]+(b[1]-a[1])*t+(b[0]-a[0])*k,9,8])
   }
  }
  const hits=[],labels=[]
  if(this.layer==='population')for(const id of homes){
   const t=this.towns[id];circle(c,...this.point(t),Math.sqrt(t.pop/20000)*2.1,'#ffc56559','#ffcf8180',.7)
  }
  for(const city of this.towns){
   if(homes.includes(city.id))continue
   const [x,y]=this.point(city)
   if(x<0||y<0||x>w||y>h)continue
   const col=city.id===this.city?'#ffcd70':'#fff3cd'
   const r=clamp(Math.sqrt(city.pop/220000)*1.25,1.1,4.2)
   if(this.layer==='population')circle(c,x,y,Math.max(1.7,Math.sqrt(city.pop/20000)*2.1),'#ffc56559','#ffcf8180',.7)
   if(this.city!==city.id&&city.pop<(z<.16?110000:z<.32?62000:z<.57?19500:z<1?5000:0))continue
   circle(c,x,y,r,col,'#18363dee',1.25)
   hits.push({x,y,w:5,h:5,id:city.id})
   if(city.pop<(z<.15?320000:z<.29?225000:z<.54?105000:z<1?30000:0))continue
   const size=city.pop>800000?14:12
   const tw=city.name.length*size*.305+5
   if(clear(x,y-11,tw,10)&&x>tw&&x<w-tw&&y>16){
    labels.push([x,y-11,city,size,tw])
    taken.push([x,y-11,tw+7,15])
   }
   // Small markers remain selectable even without a label.
  }
  for(const [x,y,city,size,tw] of labels){
   text(c,city.name,x,y,'#fff7dd','600 '+size+'px Segoe UI','center','#19382dd9')
   hits.push({x,y,w:tw,h:8,id:city.id})
  }
  if(this.layer==='routes'){
   for(const p of game.paths.filter(p=>p.src<p.dst)){
    const a=centers[p.src],b=centers[p.dst]
    c.beginPath();c.moveTo(...a);c.lineTo(...b);c.setLineDash([5,5])
    paint(c,null,'#faeabb95',1.4);c.setLineDash([])
    const x=(a[0]+b[0])/2,y=(a[1]+b[1])/2
    box(c,x-28,y-10,56,20,6,'#0f262cdb')
    text(c,p.km+' км',x,y,'#e8edd4','11px Segoe UI')
   }
  }
  for(const f of d.cargo){
   const route=game.paths.find(v=>v.src===f.src&&v.dst===f.dst)
   const a=centers[f.src],b=centers[f.dst],mid=this.point(this.towns[route.via])
   const stop=f.route?mid:null
   const color=f.broken?'#ff9184':css[f.src]
   const xy=t=>{
    if(stop){
     const at=route.leg/route.detour
     const [u,v,k]=t<at?[a,mid,t/at]:[mid,b,(t-at)/(1-at)]
     return [u[0]+(v[0]-u[0])*k,u[1]+(v[1]-u[1])*k]
    }
    const bnd=Math.sin(t*Math.PI)*.088
    return [a[0]+(b[0]-a[0])*t+(a[1]-b[1])*bnd,a[1]+(b[1]-a[1])*t+(b[0]-a[0])*bnd]
   }
   c.beginPath();c.moveTo(...a)
   if(stop)c.lineTo(...mid)
   else for(let j=1;j<=36;j++)c.lineTo(...xy(j/36))
   c.lineTo(...b)
   paint(c,null,'#092625ba',5);c.setLineDash([8,5]);paint(c,null,color,2.4);c.setLineDash([])
   if(stop){circle(c,...mid,5,'#132f30',color,2);hits.unshift({x:mid[0],y:mid[1],w:9,h:9,id:route.via})}
   const k=clamp((d.day-f.day+progress)/(f.eta-f.day),.07,.95)
   const [x,y]=xy(k),next=xy(k+.01)
   c.save();c.translate(x,y);c.rotate(Math.atan2(next[1]-y,next[0]-x))
   circle(c,0,0,10,'#092827',color,1.4);poly(c,[-4,-5,6,0,-4,5,-2,0],color);c.restore()
   if(f.kind==='mail'){
    box(c,x-10,y-7,20,14,2,'#fff1c8','#5a3822',1.4)
    c.beginPath();c.moveTo(x-9,y-6);c.lineTo(x,y+1);c.lineTo(x+9,y-6);paint(c,null,'#856344',1.4)
    circle(c,x,y,2,'#b35332')
   }else if(f.kind==='V'){
    box(c,x-24,y-31,48,17,5,'#122832',color);text(c,'Визит',x,y-22,color,'bold 10px Segoe UI')
   }else if(f.good){
    box(c,x-19,y-32,38,18,6,'#091f26ed',color)
    text(c,({F:'Еда',T:'Инстр.',E:'Ток'})[f.good],x,y-23,color,'bold 10px Segoe UI')
   }
  }
  for(const i of [0,1,2,3].sort((a,b)=>(a===this.sel)-(b===this.sel))){
   const [x,y]=shown[i],pos=centers[i],m=d.moves[i],name=this.towns[homes[i]].name
   const color=css[i],on=i===this.sel&&this.city==null
   if(Math.abs(pos[1]-y)>2){
    c.beginPath();c.moveTo(...pos);c.lineTo(x,y);paint(c,null,color,1.6);circle(c,...pos,3,color)
   }
   if(on){
    const r=33+2*Math.sin(time/460)
    circle(c,x,y,r,'#1232314d',color+'b0',1.6);circle(c,x,y,r+5,null,color+'69',1)
   }
   c.save();c.translate(x,y);if(mini)c.scale(.77,.77)
   village(c,0,-2,color,m.levelEnd,on)
   if(m.activity)settlement(c,m,time,color)
   if(m.identity){
    const shift=Math.sin(time/1400+i)*4
    c.save();c.translate(-12+shift,-18)
    circle(c,0,-6,4.2,'#f3d9b1','#092d31',1.4)
    poly(c,[-3,-2,3,-2,5,6,-5,6],color,'#1c323e',1)
    if(m.recent){circle(c,-8,-10,5,'#ffb88c','#0e252a',1);text(c,'!',-8,-10,'#113039','bold 9px Segoe UI')}
    c.restore()
   }
   c.font='600 13px Segoe UI'
   const tw=c.measureText(name).width+44
   box(c,-tw/2,15,tw,27,7,'#0d262cfa',color,on?2:1)
   text(c,'0'+(i+1),-tw/2+15,28,color,'bold 12px Consolas')
   text(c,name,11,28,'#fff9e8','600 13px Segoe UI')
   if(m.missing)circle(c,tw/2,15,5.5,'#fc745c','#12282f')
   c.restore()
   hits.unshift({x,y:y+4,w:tw*(mini?.4:.51),h:mini?31:40,id:homes[i]})
  }
  this.hits=hits
  if(this.city!=null){
   const [x,y]=this.point(this.towns[this.city])
   circle(c,x,y,10,'#ffb93d44','#ffde7f',2)
   text(c,this.towns[this.city].name,x,y-22,'#fff6bf','bold 14px Segoe UI','center','#102827')
  }
  if(this.hover&&!this.pointers.size){
   const t=this.towns[this.hover.id],msg=t.name+' · '+t.pop.toLocaleString('ru-RU')
   c.font='13px Segoe UI';const width=c.measureText(msg).width+26
   const x=clamp(this.hover.x-width/2,4,w-width-4),y=clamp(this.hover.y-73,2,h-34)
   box(c,x,y,width,31,7,'#081e26ef','#86aca7');text(c,msg,x+width/2,y+15,'white','13px Segoe UI')
  }
  const km=[10,20,50,100,200,500,1000,2000].find(k=>k*z>=41)||2000
  const x=23,y=h-22
  c.beginPath();c.moveTo(x,y-4);c.lineTo(x,y);c.lineTo(x+km*z,y);c.lineTo(x+km*z,y-4)
  paint(c,null,'#112c2a',3);paint(c,null,'#fffbdd',1.2)
  text(c,'≈ '+km+' км',x,y-13,'#fffbe6','11px Segoe UI','left','#133238')
 }
}
return AtlasMap
})()
