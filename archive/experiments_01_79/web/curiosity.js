'use strict'
const $=id=>document.getElementById(id)
const text=(id,value)=>$(id).textContent=value
const html=(id,value)=>$(id).innerHTML=value
const pad=x=>String(x).padStart(2,'0')
const num=x=>pad(x+1)
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%'
const fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const bars=items=>items.map(([name,x])=>'<div class="barline"><span>'+name+'</span><i><b style="width:'+100*x+'%"></b></i><strong>'+pct(x)+'</strong></div>').join('')
const amounts=items=>items.map(([name,x,chosen])=>'<div class="amount'+(chosen?' chosen':'')+'"><span>'+name+'</span><b>'+fmt(x)+'</b></div>').join('')
let data,trial=0,mode=0,link,loading=false,audit
const types=['Уже известно','Новое знание','Шум','Отдых']
function paint(idx){
 trial=(idx+data.scenes.length)%data.scenes.length
 const q=data.scenes[trial],d=q.choices[mode]
 const role=q.roles[d.act]
 const out=x=>num(q.doors[x])
 const isSafe=mode===1||mode===2
 $('step').value=trial+1
 text('number','Случай '+num(trial)+' / '+data.scenes.length)
 text('room','Комната '+num(q.room))
 text('intro','Возможные выходы — '+out(0)+' и '+out(1)+'. За день можно открыть один знак Г или отдохнуть.')
 html('streams',q.signals.map((pairs,i)=>'<div class="stream '+(i===d.act?'active':'')+'"><div class="spread"><strong>'+num(i)+' · '+types[q.roles[i]]+'</strong><small>'+(i===d.act?'Выбор Nous':'')+'</small></div><div class="signal">'+pairs.map(([s,v])=>'<span class="'+(v?'other ':'')+(s===3?'four':'')+'"><i>'+'АБВГ'[s]+'</i>'+out(v)+'</span>').join('')+'</div></div>').join(''))
 text('decision',d.act===3?'Выбрал отдых':'Открыл источник '+num(d.act)+' · '+types[role].toLowerCase())
 let msg=d.unique?'У этого действия самая высокая оценка. ':'У лучших действий одинаковые оценки. Ничья решена случайно. '
 if(d.act!==3)msg+='Для знака Г увидел выход '+out(d.read)+'. '
 if(mode===3)msg+='В этой ветке к моменту ответа дополнительное наблюдение забыто.'
 if(isSafe)msg+='Все потребности покрыты, экзамена не будет.'
 text('why',msg)
 html('values','<small>Ожидаемое изменение энергии</small>'+amounts(d.values.map((v,i)=>[(i===3?'':num(i)+' · ')+types[q.roles[i]],v,i===d.act])))
 $('outcome').hidden=true
 $('later').setAttribute('aria-expanded','false')
 text('later',isSafe?'Что сохранилось в памяти?':'Через 200 дней →')
 const j=q.roles.indexOf(1),ok=d.answers[j]===q.target[j]
 const counts=d.answers.filter((v,i)=>q.target[i]===v).length
 const explanation=isSafe?'Проверка на копии агента. Реальной награды за ответ нет.':'Верных ответов '+counts+' из 3. По 8 за каждый, расход 16'+(d.act===3?'.':' и 1 за наблюдение.')
 html('outcome','<b>Итог по энергии '+(d.net>0?'+':'')+d.net+'</b><p>'+explanation+'</p><p>Для нового знания (источник '+num(j)+') верен выход '+out(q.target[j])+'. Ответ Nous — '+out(d.answers[j])+(ok?', верно.':', ошибка.')+'</p>'+(d.act!==j||mode===3?'<p>Этого ответа в памяти нет. Агенту пришлось угадывать.</p>':''))
}
function examples(){
 const trap=data.scenes.findIndex(s=>s.roles[s.choices[0].act]===2)
 const win=data.scenes.findIndex(s=>s.roles[s.choices[0].act]===1&&s.choices[0].net===7)
 for(const [id,i] of [['conflict',trap],['success',win]]){
  $(id).disabled=i<0
  $(id).title=i<0?'Такого примера в первых 96 ситуациях нет':''
  $(id).onclick=()=>{mode=0;$('mode').value=0;paint(i)}
 }
 mode=0
 $('mode').value=0
 paint(0)
}
$('mode').onchange=e=>{mode=Number(e.target.value);paint(trial)}
$('prev').onclick=()=>paint(trial-1)
$('next').onclick=()=>paint(trial+1)
$('step').oninput=e=>paint(Number(e.target.value)-1)
$('later').onclick=()=>{
 $('outcome').hidden=!$('outcome').hidden
 $('later').setAttribute('aria-expanded',String(!$('outcome').hidden))
 if($('outcome').hidden)paint(trial)
 else text('later','Скрыть результат')
}
function peace(i){
 const h=data.timeline,r=h[i]
 $('window').value=i
 text('period','Дни '+fmt(r.end-data.lag+1)+'–'+fmt(r.end))
 const x=j=>56+j*14.8,y=v=>221-v*184
 let grid='',dots='',coords=[]
 for(const n of [0,.25,.5,.75,1]){
  grid+='<path d="M50 '+y(n)+'H498" stroke="'+(n===.25?'#eda968':'#ffffff30')+'" '+(n===.25?'stroke-dasharray="6 4"':'')+'/><text text-anchor="end" x="46" y="'+(y(n)+5)+'">'+pct(n)+'</text>'
 }
 h.forEach((v,j)=>{
  coords.push(x(j)+','+y(v.open))
  dots+='<circle cx="'+x(j)+'" cy="'+y(v.open)+'" r="'+(i===j?6:2.9)+'" fill="'+(i===j?'#fff':'#c0f1a8')+'"/>'
  if([0,9,19,29].includes(j))dots+='<text x="'+x(j)+'" text-anchor="middle" y="249">'+v.end+'</text>'
 })
 const line=coords.join(' ')
 html('plot','<svg viewBox="0 0 520 265" role="img" aria-label="Доля открытий в выбранный период '+pct(r.open)+'">'+grid+'<polygon points="56,221 '+line+' '+x(29)+',221" fill="#c0f1a814"/><polyline points="'+line+'" fill="none" stroke="#bcefb0" stroke-width="2.5"/><path d="M'+x(i)+' 30V221" stroke="#ffffff99" stroke-dasharray="3 4"/>'+dots+'<text class="hit" text-anchor="middle" x="'+x(i)+'" y="20">'+pct(r.open)+'</text></svg>')
 text('howOften','Новых наблюдений — '+Math.round(r.open*data.lag)+' из '+data.lag)
 html('frequency',bars([['Новое знание',r.open],['Знакомое',r.known],['Шум',r.noise],['Отдых',r.rest]]))
 text('ties','В '+pct(r.strict)+' всех решений агент однозначно предпочёл новое знание. В '+pct(r.ties)+' всех решений лучшую оценку разделили несколько действий.')
}
$('window').oninput=e=>peace(Number(e.target.value))
function cut(v){
 const sample=audit.example.examples[0]
 const scores=sample.values.map(s=>v==='loss'?Math.max(0,s):v==='gain'?Math.min(0,s):s)
 const best=Math.max(...scores),winners=scores.filter(s=>s===best).length
 const p=scores[sample.roles.indexOf(1)]===best?1/winners:0
 for(const b of document.querySelectorAll('[data-cut]'))b.setAttribute('aria-pressed',String(b.dataset.cut===v))
 text('whichDay','День '+fmt(sample.day)+' без экзаменов')
 html('past',amounts(scores.map((s,i)=>[types[sample.roles[i]],s,s===best])))
 text('prob','Вероятность открытия — '+pct(p)+'. '+(winners===1?'Один лучший вариант.':'Все варианты равноценны.'))
}
for(const b of document.querySelectorAll('[data-cut]'))b.onclick=()=>cut(b.dataset.cut)
function results(a,b){
 const m=a.means,r=b.means
 audit=b
 cut('all')
 html('shadows',bars([['Исходные оценки',r.base],['Убрали минусы',r.no_losses],['Убрали плюсы',r.no_gains]]))
 text('effect','В '+pct(r.zero/r.strict)+' случаев, когда агент строго предпочёл новое знание, его собственная оценка этого действия была нулевой. Альтернативы казались хуже.')
 html('both',bars([['Видны все итоги',r.public_open],['Появилась цена 1',r.priced_open]]))
 html('main',bars([['Польза через 200 дней',m.work_open],['Без сохранения',m.erased_open],['Первые 200 без задач',m.early_open],['Последние 1 000',m.late_open],['Знакомый покой',m.free_open],['Покой с ценой 1',m.fee_open]]))
 text('free','В знакомом бесплатном режиме '+pct(m.free_ties)+' решений пришлись на ничьи. За платное изучение в знакомом безопасном режиме агент не заплатил ни разу.')
 html('energy',amounts([['Только отдых',m.rest_energy],['Случайный выбор',m.uniform_energy],['Выбор Nous',m.work_energy,true],['Стёрли запись перед ответом',m.forgot_energy]]))
 text('benefit','Когда сведения пригодились, агент верно воспроизвёл новый устойчивый ответ в '+pct(m.work_recall)+' случаев. В безопасном бесплатном режиме проверка копии дала '+pct(m.free_recall)+'.')
}
function tabs(){
 const page=location.hash.slice(1)
 const tab=['choice','peace','cause','results'].includes(page)?page:'choice'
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
 text('status','Nous изучает закономерности и запоминает результаты…')
 $('status').hidden=false
 try{
  const seed=Number($('seed').value)
  const [g,a,b]=await Promise.all([get('/curiosity-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),get('/results/experiment-13.json'),get('/results/audit-13.json')])
  data=g
  examples()
  peace(g.timeline.length-1)
  results(a,b)
  if(link)URL.revokeObjectURL(link)
  link=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=link
  $('download').download='nous-13-'+seed+'.json'
  text('download','Мир '+seed+' ↓')
  tabs()
  $('status').hidden=true
  $('ready').hidden=false
 }catch(err){
  text('status','Не удалось построить мир. Попробуй открыть его ещё раз.')
  console.error(err)
 }finally{
  loading=false
  for(const el of $('world').elements)el.disabled=false
 }
}
$('world').onsubmit=e=>{e.preventDefault();run()}
$('random').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);run()}
run()
