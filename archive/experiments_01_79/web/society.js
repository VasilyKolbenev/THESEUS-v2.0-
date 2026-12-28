'use strict'
const $=id=>document.getElementById(id)
const text=(id,value)=>$(id).textContent=value
const html=(id,value)=>$(id).innerHTML=value
const pad=x=>String(x).padStart(2,'0')
const num=x=>pad(x+1)
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%'
const fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const bars=items=>items.map(([name,x])=>'<div class="barline"><span>'+name+'</span><i><b style="width:'+100*x+'%"></b></i><strong>'+pct(x)+'</strong></div>').join('')
let data,link,loading=false,tick=0,pair=0,mode='keep',view=0
const names=['Дефицит','Неопределённость','Взаимопомощь','Изобилие']
const items=['Запас','Прогноз','Передача','Отдых']
const signs=['○','△']
const levers=['левый','правый']
const label=i=>num(i)+' · '+names[i]
const line=(s,v)=>'<div class="pairline"><span>'+s+'</span><b>'+v+'</b></div>'
const pressed=(id,on)=>$(id).setAttribute('aria-pressed',String(on))
const tiles=(xs,n,top)=>'<div class="tiles">'+xs.map((v,k)=>'<div class="'+(k===n?'chosen':'')+'"><small>'+top+' '+(k+1)+'</small><b>'+v+'</b></div>').join('')+'</div>'
function frame(n){
 const offset=Number($('schedule').value)*24
 const f=data.frames[offset+tick*2+n]
 const s=n!==pair||mode==='keep'?f.sign:mode==='flip'?1-f.sign:0
 const lever=data.rules[f.j].read[s]
 return {...f,s,action:lever,hit:lever===f.truth}
}
function diagram(f,k){
 const color=f.hit?'#b9edaa':'#ffb88f'
 const node=(i,x,c,receive)=>'<g transform="translate('+x+',58)"><circle r="41" fill="none" stroke="'+c+'" opacity=".24"/><circle r="34" fill="none" stroke="'+c+'" stroke-dasharray="2 5"/><circle r="27" fill="'+c+'"/>'+(receive?'<circle r="23" stroke="#154639" stroke-width="1" fill="none"/>':'')+'<text class="id" y="8">'+num(i)+'</text><text class="name" y="67">'+names[i]+'</text></g>'
 return '<g transform="translate(0,'+(k*151+5)+')"><rect x="1" y="1" width="518" height="141" rx="18" stroke="'+(k===pair?'#96cfb2':'#74938644')+'" fill="'+(k===pair?'#ffffff0d':'#ffffff03')+'"/>'+
 node(f.i,98,'#a8e7d7',false)+node(f.j,422,'#e3dfab',true)+
 '<path d="M142 58H224 M296 58H375 l-8 -5 M375 58l-8 5" stroke="'+color+'" stroke-width="1.8" fill="none"/>'+
 '<rect x="231" y="30" width="58" height="54" rx="12" fill="#062c29"/><text x="260" y="67" class="sign">'+signs[f.s]+'</text>'+
 '<text x="260" y="107" class="outcome '+(f.hit?'':'fail')+'">'+(f.hit?'Открыто':'Закрыто')+'</text></g>'
}
function play(){
 const a=frame(0),b=frame(1),f=pair?b:a
 const newSet=$('schedule').value==='1'
 const stat=data.stats,key=newSet?'new_':''
 $('clock').value=tick
 text('tick','Такт '+pad(tick+1)+' / 12')
 text('score',(+a.hit + +b.hit)+' из 2')
 html('drawing','<svg viewBox="0 0 520 308" role="img" aria-label="Две пары обмениваются сигналами">'+diagram(a,0)+diagram(b,1)+'</svg>')
 text('story',num(f.i)+' передаёт знак для '+num(f.j))
 text('reason','Nous '+num(f.i)+' ожидает, что сосед выберет дверь '+(f.pred+1)+'. Код этой двери — '+f.bit+'. Отправленный знак — '+signs[f.sign]+'.')
 html('gates',tiles(f.bits,f.pred,'Дверь'))
 for(const id of ['keep','flip','zero'])pressed(id,mode===id)
 pressed('first',pair===0);pressed('second',pair===1)
 $('decision').className=f.hit?'':'miss'
 html('decision','Получен '+signs[f.s]+'. Выбран '+levers[f.action]+' рычаг. Нужен '+levers[f.truth]+'.<strong>Дверь '+(f.actual+1)+(f.hit?' открылась.':' осталась закрыта.')+'</strong>')
 text('comparison','При той же замене во всех парах — '+pct(stat[key+({keep:'pair',flip:'flip',zero:'constant'})[mode]])+' успехов. При перемешивании — '+pct(stat[key+'shuffle'])+'.')
 text('conclusion','Мир '+data.seed+' · '+(stat.common?'Один код на всех':'Единого кода нет')+'. Знакомые связи — '+pct(stat.pair)+', новые — '+pct(stat.new_pair)+'.')
}
$('back').onclick=()=>{tick=(tick+11)%12;play()}
$('next').onclick=()=>{tick=(tick+1)%12;play()}
$('clock').oninput=e=>{tick=+e.target.value;play()}
$('schedule').onchange=()=>{tick=0;play()}
$('first').onclick=()=>{pair=0;play()}
$('second').onclick=()=>{pair=1;play()}
for(const id of ['keep','flip','zero'])$(id).onclick=()=>{mode=id;play()}
function viewpoint(){
 const f=data.views.find(x=>x.i===+$('who').value&&x.j===+$('target').value&&x.view===view)
 pressed('closed',!view);pressed('visible',view)
 text('viewTitle',label(f.j)+' выбирает дверь')
 text('cue','Датчик '+f.cue+'. '+(view?'Перестановку видно.':'Перестановка скрыта от '+num(f.j)+'.')+' Наблюдатель '+num(f.i)+' видит обе раскладки.')
 html('boards',f.layouts.map((xs,n)=>'<h3>'+(n?'После':'До')+' перестановки'+(view===n?' · доступно при выборе':'')+'</h3>'+tiles(xs.map(x=>items[x]),f.slot,'№')).join(''))
 text('estimate','Прогноз '+(f.pred+1)+', выбор '+(f.slot+1))
 html('perspectives',line('Ожидаемый предмет',items[f.token])+line('По выбранной раскладке',f.belief?'после':'до')+line('Только по новой раскладке','дверь '+(f.current+1))+line('Через свои предпочтения','дверь '+(f.mine+1)))
 text('replay','Из двух дорожек Nous выбрал №'+(f.track+1)+'. На дорожке №'+(f.tape+1)+' — запись. Ниже показана доля совпадений с лучшим прогнозом на обучении.')
 html('tracks',bars([['Действия соседа',f.reliability[0]],['Запись',f.reliability[1]]]))
}
const options=skip=>names.map((n,i)=>i===skip?'':'<option value="'+i+'">'+label(i)+'</option>').join('')
function choose(){
 html('target',options(+$('who').value))
 viewpoint()
}
$('who').onchange=choose
$('target').onchange=viewpoint
$('closed').onclick=()=>{view=0;viewpoint()}
$('visible').onclick=()=>{view=1;viewpoint()}
function language(){
 const n=+$('age').value,h=data.history[n]
 text('epoch','К такту '+h.t+' · '+pct(h.rate)+' за блок')
 html('curve',data.history.map((v,i)=>'<b title="'+v.t+' · '+pct(v.rate)+'" class="'+(i===n?'active':'')+'" style="height:'+(v.rate*100)+'%"></b>').join(''))
 html('lexicon',line('Nous','Код → знак &nbsp; / &nbsp; Знак → рычаг')+h.rules.map((r,i)=>line(num(i),'0→'+signs[r.send[0]]+' &nbsp;1→'+signs[r.send[1]]+'　 /　○→'+r.read[0]+' &nbsp;△→'+r.read[1])).join(''))
 let box='<b>↘</b>'+names.map((_,j)=>'<b>'+num(j)+'</b>').join('')
 for(let i=0;i<4;i++){
  box+='<b>'+num(i)+'</b>'
  for(let j=0;j<4;j++){
   const k=data.links.findIndex(z=>z.i===i&&z.j===j)
   if(k<0){box+='<span>·</span>';continue}
   const x=data.links[k].rate
   box+='<span class="sq '+(x<.6?'low ':'')+(k>=8?'held':'')+'">'+Math.round(100*x)+'%</span>'
  }
 }
 html('matrix',box)
 html('transfer',bars([['Знакомые направления',data.stats.pair],['Новые направления',data.stats.new_pair]]))
 text('shared',data.stats.common?'Все четверо одинаково передают и читают биты. Рычаг 0 — левый, 1 — правый.':'Правила различаются или часть участников игнорирует сигнал. Рычаг 0 — левый, 1 — правый.')
}
$('age').oninput=language
function results(a,b){
 const m=a.means,r=b.means
 text('overall','Общий код в '+a.unified+' из '+a.n+' миров')
 html('population',bars([['Прогноз позиции',m.position],['Прогноз записи',m.tape],['Знакомые направления',m.pair],['Знаки перемешаны',m.shuffle],['Без учёта ширмы',m.now],['Новые направления',m.new_pair],['Обе пары успешны',m.both],['Обе при перемешивании',m.shuffled_both]]))
 html('checks',bars([['Сосед против записи',r.live],['Сосед против автомата',r.vs_copy],['Пары из одного мира',r.known],['Подмена получателя',r.cross]]))
 text('limits','У автомата только два ответа. Он повторил каждый выбор рычага замороженного партнёра. В '+b.direct+' мирах сложился общий прямой код, в '+b.reverse+' — обратный.')
 text('contacts','После ещё 2 400 тактов на старых связях точность в пропущенных направлениях — '+pct(r.restricted)+'. Если эти связи включить в обучение — '+pct(r.broad)+'.')
}
function reset(){
 tick=pair=view=0
 mode='keep'
 $('schedule').value=0
 $('age').value=47
 html('who',options(-1))
 $('who').value=1
 choose()
 play()
 language()
}
$('demo').onclick=()=>{$('seed').value=42;run()}
$('contrast').onclick=()=>{$('seed').value=80010;run()}
function tabs(){
 const page=location.hash.slice(1)
 const tab=['room','view','signs','controls'].includes(page)?page:'room'
 for(const b of document.querySelectorAll('[data-tab]')){
  const on=b.dataset.tab===tab
  b.setAttribute('aria-pressed',String(on))
  $(b.dataset.tab).hidden=!on
 }
}
for(const b of document.querySelectorAll('[data-tab]'))b.onclick=()=>{history.pushState(null,'','#'+b.dataset.tab);tabs()}
window.onhashchange=tabs
window.onpopstate=tabs
async function get(uri,opts){
 const r=await fetch(uri,opts)
 if(!r.ok)throw Error(r.status)
 return r.json()
}
async function run(){
 if(loading||!$('world').reportValidity())return
 loading=true
 for(const el of $('world').elements)el.disabled=true
 $('ready').hidden=true
 text('status','Четыре Nous учатся в одной комнате…')
 $('status').hidden=false
 try{
  const seed=Number($('seed').value)
  const [g,a,b]=await Promise.all([get('/society-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),get('/results/experiment-15.json'),get('/results/audit-15.json')])
  data=g
  reset()
  results(a,b)
  if(link)URL.revokeObjectURL(link)
  link=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=link
  $('download').download='nous-15-'+seed+'.json'
  text('download','Мир '+seed+' ↓')
  tabs()
  $('status').hidden=true
  $('ready').hidden=false
 }catch(err){
  text('status','Не удалось воспроизвести мир. Попробуй открыть его ещё раз.')
  console.error(err)
 }finally{
  loading=false
  for(const el of $('world').elements)el.disabled=false
 }
}
$('world').onsubmit=e=>{e.preventDefault();run()}
$('random').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);run()}
run()
