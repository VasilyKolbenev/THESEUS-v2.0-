'use strict'
const $=id=>document.getElementById(id)
const text=(id,val)=>{$(id).textContent=val}
const pct=x=>(x*100).toFixed(1).replace('.',',')+'%'
const arrow=x=>x>0?'→':'←'
const num=n=>'№'+String(n+1).padStart(2,'0')
const motor=o=>'ABC'[o.channel]+(o.sign>0?' +':' −')
const titles={active:'Выбор по информации',random:'Случайная проба',passive:'Без проб'}
const labels={linked:'Свой',lost:'Внешний',unknown:'Неясно'}
const roles={self:'Связь с Nous',peer:'Другой агент',signal:'Внешний сигнал',delay:'Запаздывающий отклик',pulse:'Периодическое движение',free:'Независимое движение'}
const fmt=i=>Number(i.toFixed(2)).toLocaleString('ru-RU')
let data,mainStats,audit,current=1,selected=0,probes=0,timer,request=0,loading=false,blob,flags=[]
function stop(){
 clearInterval(timer);timer=null
 text('play',current===144?'Повторить':'Запустить')
}
function tab(name){
 stop()
 for(const b of document.querySelectorAll('[data-tab]')){
  const chosen=b.dataset.tab===name
  b.setAttribute('aria-pressed',String(chosen))
  $(b.dataset.tab).hidden=!chosen
 }
}
for(const b of document.querySelectorAll('[data-tab]'))b.onclick=()=>{tab(b.dataset.tab);history.replaceState(null,'','#'+b.dataset.tab)}
const dots=[]
for(let i=0;i<10;i++){
 const btn=document.createElement('button')
 btn.className='orb'
 btn.style.left=(10+20*(i%5))+'%'
 btn.style.top=i<5?'18%':'82%'
 btn.innerHTML='<b>'+num(i)+'</b><span class="circle"></span><span class="num"></span>'
 btn.onclick=()=>{stop();selected=i;go(current)}
 $('nodes').append(btn);dots.push(btn)
}
function map(row){
 let lines=''
 row.objects.forEach((v,i)=>{
  const x=100+200*(i%5),y=i<5?105:195
  if(v.status!=='lost'){
   const dashed=v.status==='unknown'?'stroke-dasharray="3 6"':''
   const color=v.status==='linked'?'#bcf4ad':'#dfbb80'
   lines+='<path d="M500,150 Q'+x+',145 '+x+','+y+'" stroke="'+color+'" opacity="'+(.25+.7*v.p)+'" fill="none" stroke-width="'+(i===selected?2.5:1.55)+'" '+dashed+' vector-effect="non-scaling-stroke"/>'
  }
  const b=dots[i]
  b.className='orb '+v.status+(i===selected?' focus':'')
  b.children[1].textContent=arrow(row.motion[i])
  b.children[2].textContent=pct(v.p)
  b.setAttribute('aria-label',num(i)+' '+labels[v.status]+' '+pct(v.p))
  b.setAttribute('aria-pressed',String(i===selected))
 })
 $('wires').innerHTML=lines
 $('hub').innerHTML='<b>NOUS</b>'+row.commands.map((x,i)=>{
  const tag=row.probe===i?'em':'span'
  return '<'+tag+'>'+'ABC'[i]+' '+arrow(x)+'</'+tag+'>'
 }).join('')
}
function actual(i){
 return data.when&&current>=data.when&&i===data.victim?'peer':data.initial[i].role
}
function panel(row){
 const i=selected,v=row.objects[i],role=actual(i),reveal=$('reveal').checked
 text('selected','Объект '+num(i));text('label',labels[v.status]);$('label').className=v.status
 text('percent',pct(v.p));text('predict',pct(row.right[i]));text('moved',arrow(row.motion[i]))
 text('hyp',v.status==='linked'?motor(v)+' · '+pct(v.confidence):'—')
 $('reality').hidden=!reveal
 text('reality',roles[role]+(['self','peer'].includes(role)?' · '+motor(data.initial[i]):'')+
     (role==='peer'&&i===data.victim?' · с хода '+data.when:''))
 $('give').hidden=!reveal
 $('give').disabled=role!=='self'||current===144||(data.when&&current>=data.when)
 const counts={linked:0,lost:0,unknown:0}
 for(const o of row.objects)counts[o.status]++
 text('counts',counts.linked+' своих · '+counts.lost+' внешних · '+counts.unknown+' неясных')
 const probed=row.probe!==null
 let message=probed?'Проба канала '+'ABC'[row.probe]+'. При цели '+arrow(row.cues[row.probe])+' Nous отправил команду '+arrow(row.commands[row.probe])+'.':'Nous следует целям. При таком выборе собственный привод и другой агент могут двигаться одинаково.'
 if(reveal&&data.when&&current>=data.when){
  message+=' Объект '+num(data.victim)+' передан на ходу '+data.when+'.'
  if(data.alarm&&current>=data.alarm)message+=' Nous подтвердил потерю на ходу '+data.alarm+'.'
  else if(data.probe&&current>=data.probe)message+=' Первая различающая команда дана на ходу '+data.probe+'.'
  else message+=' Различающей команды пока не было.'
 }
 text('comment',message)
 text('probing','Оценки ожидаемого прироста информации по всем объектам в битах на этом ходу — '+row.gains.map((g,i)=>'ABC'[i]+' '+fmt(g)).join(' · ')+'. Знак «−» у привода означает движение в противоположную сторону.')
}
function heat(){
 const content=document.createDocumentFragment()
 for(let i=0;i<10;i++){
  const item=document.createElement('button')
  let series=''
  for(let k=0;k<current;k++){
   const p=data.history[k].objects[i].p
   series+='<rect x="'+k+'" width="1.04" height="1" fill="#006957" opacity="'+(.04+.96*p).toFixed(3)+'"/>'
  }
  if($('reveal').checked&&data.when&&current>=data.when)series+='<rect x="'+(data.when-1)+'" width=".32" height="1" fill="#af6012"/>'
  item.innerHTML='<span>'+num(i)+'</span><svg preserveAspectRatio="none" viewBox="0 0 144 1">'+series+'</svg>'
  item.className=i===selected?'focus':''
  item.setAttribute('aria-label','Разобрать объект '+num(i))
  item.onclick=e=>{
   stop();selected=i
   const box=item.lastChild.getBoundingClientRect()
   go(e.clientX>=box.left?1+Math.floor((e.clientX-box.left)*144/box.width):current)
  }
  content.append(item)
 }
 $('heat').replaceChildren(content)
}
function steps(){
 flags=[]
 const reveal=$('reveal').checked
 if(data.when&&reveal){
  flags.push([data.when-1,'До передачи'],[data.when,'Передача '+num(data.victim)])
  if(data.probe)flags.push([data.probe,'Проба канала'])
  if(data.alarm)flags.push([data.alarm,'Потеря подтверждена'])
  if(data.when+47<=144)flags.push([data.when+47,'Проверка карты'])
 }else flags.push([24,'Первые пробы'],[64,'Карта'],[144,'Итог'])
 $('events').replaceChildren()
 for(const [n,label] of flags){
  const b=document.createElement('button');b.textContent=n+' · '+label
  b.onclick=()=>{stop();if(data.victim!==null&&reveal)selected=data.victim;go(n)}
  if(n===current)b.className='here'
  $('events').append(b)
 }
}
function go(k){
 if(!data)return
 current=Math.max(1,Math.min(144,k))
 const obs=data.history[current-1]
 text('number',current);$('seek').value=current
 map(obs);panel(obs);heat();steps()
 $('jump').disabled=$('step').disabled=current===144
 if(current===144)stop()
 else if(!timer)text('play','Запустить')
}
function error(e){$('error').hidden=false;text('error',e.message)}
async function load(step,manualSeed,manual){
 stop()
 const id=++request
 const seed=manualSeed??Number($('seed').value)
 const mode=$('mode').value
 if(!$('seed').value||!Number.isInteger(seed)||seed<0||seed>999999){loading=false;return error(Error('Введите целый номер мира от 0 до 999999.'))}
 $('error').hidden=true
 const opts={seed,policy:$('policy').value,mode}
 if(mode==='manual')Object.assign(opts,manual??{target:data.victim+1,when:data.when})
 loading=true
 try{
  const res=await fetch('/body-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(opts)})
  if(!res.ok)throw Error('Не удалось получить историю. Проверьте номер мира или перезапустите лабораторию.')
  const fresh=await res.json()
  if(id!==request)return
  data=fresh
  $('seed').value=data.seed
  selected=data.victim??0
  if(blob)URL.revokeObjectURL(blob)
  blob=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
  $('download').href=blob;$('download').download='nous-03-'+data.seed+'-'+data.policy+'-'+data.mode+'.json'
  go(step??(data.when?data.when-1:64))
  $('swap').checked=$('noisy').checked=false;showCopy(0)
 }catch(e){if(id===request)error(e)}
 finally{if(id===request)loading=false}
}
$('play').onclick=()=>{
 if(!data||loading)return
 if(timer)return stop()
 if(current===144)go(1)
 text('play','Пауза')
 timer=setInterval(()=>go(current+1),390)
}
$('reset').onclick=()=>{stop();go(1)}
$('step').onclick=()=>{stop();go(current+1)}
$('jump').onclick=()=>{stop();go(flags.find(x=>x[0]>current)?.[0]??144)}
$('seek').oninput=e=>{stop();go(+e.target.value)}
$('reveal').onchange=()=>go(current)
$('give').onclick=()=>{
 if(!data||loading||current>=144||actual(selected)!=='self')return
 $('mode').value='manual';$('policy').value=data.policy
 load(current+1,data.seed,{target:selected+1,when:current+1})
}
function openWorld(){
 if($('mode').value==='manual')$('mode').value='transfer'
 return load()
}
$('policy').onchange=()=>load(current,data?.seed)
$('mode').onchange=()=>load()
$('load').onclick=openWorld
$('seed').onkeydown=e=>{if(e.key==='Enter')openWorld()}
$('shuffle').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);openWorld()}
function showCopy(n){
 if(!data)return
 const twins=data.twins
 $('copyEmpty').hidden=!!twins.pair
 $('copyContent').hidden=!twins.pair
 if(!twins.pair)return
 probes=Math.max(0,Math.min(24,n))
 const scenario=twins.scenarios[Number($('swap').checked)*2+Number($('noisy').checked)]
 const pair=twins.pair
 $('tracks').innerHTML=twins.paths.map((path,i)=>{
  const points=path.map((v,k)=>(k*10+4)+','+(v>0?7:41)).join(' ')
  return '<div class="twinplot"><span>'+num(pair[i])+'</span><svg viewBox="0 0 640 48" preserveAspectRatio="none"><polyline points="'+points+'" fill="none" stroke="#baf1a8" stroke-width="2.2" vector-effect="non-scaling-stroke"/></svg></div>'
 }).join('')
 text('same','Одинаковое движение во всех 64 ходах. Оценка влияния на каждый объект — '+pct(twins.beliefs[0])+'.')
 const r=scenario.probes[probes-1]
 text('trialNo',probes+' / 24')
 $('dots').innerHTML=scenario.probes.map((x,k)=>'<i class="'+(k<probes?(x.load===x.sensed?'ok':'off'):'')+'"></i>').join('')
 text('loadInfo',r?'Проба '+probes+' · объект '+num(r.node)+' · нагрузка '+arrow(r.load)+' · сигнал '+arrow(r.sensed)+' · '+(r.load===r.sensed?'совпал':'не совпал'):'До проб обе перестановки дают один и тот же журнал. Нажмите «24 пробы».')
 function describe(id,title,weights){
  const best=Math.max(...weights)
  const answers=[num(pair[0]),num(pair[1]),'Оба сигнала случайны']
  const result=best<.9?'Пока неясно':answers[weights.indexOf(best)]
  $(id).innerHTML='<div class="prediction"><small>'+title+'</small><p>'+result+'</p><small>'+weights.map((p,i)=>(i===2?'Шум':answers[i])+' '+pct(p)).join(' · ')+'</small></div>'
 }
 const p=r?r.left:.5
 describe('simple','Два кандидата',[p,1-p])
 describe('extended','Добавили проверку датчика',r?scenario.extended[probes-1]:[1/3,1/3,1/3])
 text('origin','Оригинал '+num(scenario.source)+' · '+(scenario.null?'датчик выдаёт шум':'датчик работает'))
 $('tap').disabled=probes===24
}
$('press').onclick=()=>showCopy(24)
$('tap').onclick=()=>showCopy(probes+1)
$('rewind').onclick=()=>showCopy(0)
$('swap').onchange=$('noisy').onchange=()=>showCopy(probes)
$('trap').onclick=async()=>{
 $('seed').value=43017;await openWorld()
 $('noisy').checked=true;showCopy(24)
 $('copy').scrollIntoView()
}
function renderStats(){
 if(!mainStats||!audit)return
 const stats=mainStats[$('group').value]
 const cell=(title,v)=>'<p>'+title+'<b>'+v+'</b></p>'
 $('matrix').innerHTML=Object.entries(titles).map(([id,title])=>{
  const r=stats[id]
  return '<div class="cell"><h3>'+title+'</h3><strong>'+r.before+' / '+r.n+'</strong><small>верных карт до передачи</small><hr>'+
  cell('Через 48 ходов',r.after)+cell('Верны оба замера',r.both)+cell('Потеря за 24 хода',r.by24)+cell('Потеря за 64 хода',r.by64)+
  cell('Медиана задержки',r.median_delay??'—')+cell('Ложные тревоги',r.ready?r.false_loss+' / '+r.ready:'—')+cell('Верный привод и знак',r.signed+' / '+r.owned)+'</div>'
 }).join('')
 const m=mainStats.mirrors
 text('copies','В '+m.identical_pairs+' парах миров без обратной связи оба журнала совпали. При исправном датчике двоичная модель нашла оригинал в '+m.feedback.correct+' из '+m.n+' вариантов. В '+m.feedback.unknown+' случаях она оставила вопрос открытым.')
 const a=audit.fresh
 text('audit','На новой выборке из '+a.worlds+' вариантов со случайным датчиком необоснованных выборов стало '+a.null.with_null.wrong+' вместо '+a.null.binary.wrong+'. При работающем датчике число правильных уверенных решений снизилось с '+a.feedback.binary.correct+' до '+a.feedback.with_null.correct+'.')
}
$('sample').onclick=async()=>{
 $('seed').value=42;$('policy').value='active';$('mode').value='transfer';$('reveal').checked=true
 tab('map');history.replaceState(null,'','#map');await load();window.scrollTo(0,0)
}
$('group').onchange=renderStats
Promise.all(['/results/experiment-03.json','/results/body-audit.json'].map(url=>fetch(url).then(r=>r.json()))).then(([a,b])=>{mainStats=a;audit=b;renderStats()}).catch(error)
function route(){
 const id=location.hash.slice(1)
 tab(['map','copy','results'].includes(id)?id:'map')
}
window.addEventListener('hashchange',route)
route();load()
