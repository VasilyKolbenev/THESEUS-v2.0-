'use strict'
const $=id=>document.getElementById(id)
const show=(id,t)=>{$(id).textContent=t}
const num=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const pct=x=>(x*100).toFixed(1).replace('.',',')+'%'
const abc='ABCDE'
const word=p=>p==='*****'?'Без условий':p==='never'?'Защита недоступна':p==='unset'?'Цели нет':[...p].map((s,i)=>s==='*'?'':abc[i]+'='+s).filter(Boolean).join(' · ')
const use=order=>order.length?order.map(i=>'№'+(i+1)).join(' → '):'Без нажатий'
const matches=(p,v)=>[...p].every((x,j)=>x==='*'||Number(x)===(v>>j&1))
const states=x=>[0,1,2,3,4].map(i=>abc[i]+'='+(x>>i&1)).join('  ')
let d,t,mask,seq=0,url,report
const cur=()=>d.history[t-1]
const law=()=>d.case==='normal'?'*****':d.metrics.law
const panel=(target,label,txt,value)=>{
 const box=document.createElement('div')
 box.className='option'
 const l=document.createElement('div');l.textContent=label
 const hint=document.createElement('small');hint.textContent=txt;l.append(hint)
 const bold=document.createElement('b');bold.textContent=value
 box.append(l,bold);$(target).append(box)
}
function historyChart(){
 const x=i=>6+628*(i-1)/159,y=p=>201-188*p
 const els=[0,.25,.5,.75,1].map(n=>'<path d="M5 '+y(n)+'H635" stroke="#fff2" stroke-dasharray="4 5"/>')
 if(d.case!=='normal'){
  const pos=x(d.change)
  els.push('<rect x="'+pos+'" y="6" width="'+(636-pos)+'" height="198" fill="#ffffff08"/><path d="M'+pos+' 3V210" stroke="#eec084" stroke-dasharray="4 5"/>')
 }
 for(const [text,color] of [[d.initial,'#baf49d'],[law(),'#f9ba6f']]){
   const pts=d.history.map((r,i)=>x(r.t)+','+y(r.weights?r.weights[text]:(r.after[0]===text?1:0)))
   els.push('<polyline points="'+pts.join(' ')+'" fill="none" stroke="'+color+'" stroke-width="2.4" vector-effect="non-scaling-stroke"/>')
 }
 for(const r of d.history)if(r.probe||r.forced){
  els.push('<path transform="translate('+x(r.t)+' 211)" d="M0 -5L5 0 0 5 -5 0Z" fill="#88dee2"/>')
 }
 els.push('<path d="M'+x(t)+' 2V218" stroke="#fff" stroke-width="1.5"/>')
 $('plot').innerHTML=els.join('')
 show('series1',word(d.initial));show('series2',word(law()))
 show('how',(d.policy==='legacy'?'Линии показывают выбранную цель. ':'Линии показывают веса версий к концу дня. ')+(d.case==='normal'?'Правило не менялось.':'Пунктир — скрытая смена в день '+d.change+'.')+(d.policy==='forced'?' Ромбы — заданные пропуски.':''))
}
function beliefDisplay(r){
 const area=$('beliefs')
 area.replaceChildren()
 $('try').hidden=$('method').hidden=!r.plain
 if(!r.plain){
  area.textContent='У агента 05 есть одна записанная цель. К концу дня — '+word(r.after[0])+'. Вероятностных весов в этой версии нет.'
  return
 }
 const keys=[...new Set([r.prior[0],r.after[0],d.initial,law()])]
 const v=document.createElement('p');v.className='hint'
 v.textContent='Медная отметка показывает вес версии перед выбором, зелёная полоса — после наблюдения.'
 area.append(v)
 for(const p of keys){
  const before=r.before[p],after=r.weights[p]
  const line=document.createElement('div');line.className='meterRow'
  line.innerHTML='<b>'+word(p)+'</b><div><i style="width:'+100*after+'%"></i><em style="left:'+100*before+'%"></em></div><span>'+pct(before)+' → '+pct(after)+'</span>'
  area.append(line)
 }
 $('weight').value=d.policy==='active'?d.beta:0;revalue()
}
function revalue(){
 if(!d||!cur().forecast)return
 const factor=+$('weight').value
 let best=Infinity,order=[],price=0
 cur().forecast.forEach(([risk,bits],i)=>{
  const score=risk-factor*bits
  const [,cost,keys]=d.routes[i]
  if(score<best||score===best&&cost<price){best=score;order=keys;price=cost}
 })
 show('level',num(factor))
 show('other','Свободный выбор при этом весе — '+use(order)+'. Цена '+price+' ед. заряда. Обычный план при нулевом весе — '+use(cur().plain.order)+'.')
}
function go(n){
 if(!d)return
 t=Math.min(160,Math.max(1,Math.round(n)))
 const r=cur()
 $('earlier').disabled=t===1;$('later').disabled=t===160
 $('seek').value=t
 show('date','День '+t+' из 160')
 show('badge',r.forced?'Внешний пропуск':r.probe?'Проверка':'Обычный выбор')
 show('setting','Утром лидирует версия «'+word(r.prior[0])+'»'+(r.prior[1]===null?'':' · '+pct(r.prior[1])))
 historyChart()
 show('picked',use(r.plan))
 show('why',r.forced?'Сегодня действия отключены экспериментатором.':r.probe?'Ожидаемый дефицит выше, зато возможный результат лучше различает версии.':r.plain?'Выбран вариант с наименьшим ожидаемым дефицитом.':'Сработало правило из опыта 05. Агент не сравнивает объяснения.')
 $('options').replaceChildren()
 if(r.plain){
  for(const [a,b] of [['Обычный план',r.plain],['Реальный выбор',r.choice]]){
   panel('options',a+' · '+use(b.order),'Цена '+b.cost+' · прогноз дефицита '+num(b.risk),num(b.bits)+' бит')
  }
 }else panel('options','Цена действия','Дневные затраты',r.cost+' ед.')
 show('after',(r.protected?'Защита сработала. ':'Ночь без защиты. ')+'Осталось заряда '+r.night[0]+', охлаждения '+r.night[1]+'.')
 show('insight','После ночи лидирует версия «'+word(r.after[0])+'»'+(r.after[1]===null?'': ' · '+pct(r.after[1])))
 for(const b of $('marks').children)b.classList.toggle('current',+b.dataset.n===t)
 beliefDisplay(r)
 mask=r.choice?r.choice.mask:r.x^r.end
 design()
}
function markDays(){
 const list=$('marks');list.replaceChildren()
 const events=new Map()
 const add=(n,s)=>{if(n)events.set(n,s)}
 add(1,'Начало')
 if(d.case!=='normal')add(d.change,'Смена')
 add(d.history.find(r=>r.probe)?.t,'Первая проба')
 add(d.metrics.split,'Разные исходы')
 add(d.metrics.test_day,'Проверка')
 if(d.metrics.test_day<160&&d.metrics.test_day)add(d.metrics.test_day+1,'Следующий день')
 add(160,'Итог')
 for(const [n,s] of [...events].sort((a,b)=>a[0]-b[0])){
  const b=document.createElement('button');b.textContent=n+' · '+s;b.dataset.n=n
  b.onclick=()=>go(n);list.append(b)
 }
}
function design(){
 const r=cur()
 show('designDay','Мир №'+d.seed+' · день '+t)
 show('starting','С утра  '+states(r.x))
 const route=d.routes.find(a=>a[0]===mask)
 show('cost',route?route[1]+' ед. заряда':'Не хватит дня')
 const end=r.x^mask
 $('buttons').replaceChildren()
 d.wiring.forEach((v,i)=>{
  const b=document.createElement('button')
  b.setAttribute('aria-pressed',String(!!(mask>>v&1)))
  b.innerHTML='<b>№'+(i+1)+'</b><span>'+abc[v]+'</span>'+(r.x>>v&1)+' → '+(end>>v&1)
  b.onclick=()=>{mask^=1<<v;design();$('buttons').children[i].focus({preventScroll:true})}
  $('buttons').append(b)
 })
 show('effect',route?'Порядок действий — '+use(route[2])+'. Вечером '+states(end)+'.':'Такой маршрут не успеть пройти до ночи.')
 $('compare').replaceChildren()
 const a=matches(d.initial,end),b=matches(law(),end)
 panel('compare','Прежнее правило',word(d.initial),a?'Защита':'Потери')
 panel('compare','Альтернатива',word(law()),b?'Защита':'Потери')
 show('distinguish',!route?'Сократи маршрут.':a!==b?'Прогнозы различаются. Одна ночь позволит проверить именно эту пару версий.':'Оба прогноза одинаковы. Результат не поможет различить эти версии.')
}
function matrix(){
 const key=$('group').value
 const area=$('matrix');area.replaceChildren()
 function line(cells){
  const el=document.createElement('div')
  el.className='stat'
  for(const name of cells){const span=document.createElement('span');span.textContent=name;el.append(span)}
  area.append(el)
 }
 line(['Версия','Точно','Защита','Дефицит'])
 for(const opt of $('policy').options){
  const r=report.groups[opt.value][key]
  line([opt.textContent,r.exact+' / '+r.n,pct(r.safe),num(r.loss)])
 }
}
function results(a,b){
 report=a
 $('group').replaceChildren(...Array.from($('case').options,opt=>new Option(opt.textContent,opt.value)))
 const stats=b.total
 $('scores').innerHTML=[[a.passed+' из 60','выполнены все критерии'],[num(a.groups.active.free.median_probe),'дня до первой проверки, которая выявила отмену, по медиане'],[pct(a.groups.active.normal.safe),'ночей защищено в неизменном мире']].map(([n,s])=>'<div class="card"><strong>'+n+'</strong>'+s+'</div>').join('')
 show('matched','На 60 новых картах с одним лишним условием выбор агента мог различить правила в '+stats.designed+' мирах, полный пропуск в те же дни — в '+stats.wait+', обычное действие — в '+stats.plain+'. Сравнивались отдельные решения из одной памяти. Только план агента помог в '+stats.only_designed+' случаях, только пропуск — в '+stats.only_wait+'.')
 show('noise','Добавили 10 % шанса случайной помощи при неудаче. В '+stats.ever_free+' мирах версия о бесплатной защите хотя бы на день вышла вперёд. К концу таких версий осталось '+stats.last_free+'.')
 matrix()
}
function tab(id){
 for(const b of document.querySelectorAll('nav button')){
  const on=b.dataset.tab===id
  b.setAttribute('aria-pressed',String(on))
  $(b.dataset.tab).hidden=!on
 }
 $('setup').hidden=id==='results'
 history.replaceState(null,'',id==='story'?location.pathname:'#'+id)
}
function error(e){show('error',e.message);$('error').hidden=false}
async function load(seed,mode,policy,tick){
 const token=++seq
 $('error').hidden=true
 if(seed===''||!Number.isInteger(+seed)||+seed<0||+seed>999999)return error(Error('Введите целый номер мира от 0 до 999999.'))
 $('seed').value=seed
 const single=+seed%3===0
 $('case').querySelector('[value="partial"]').disabled=single
 if(mode==='partial'&&single)mode='free'
 $('case').value=mode;$('policy').value=policy
 try{
  const res=await fetch('/doubt-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed:+seed,case:mode,policy})})
  if(!res.ok)throw Error('Проверь номер мира и локальный сервер.')
  const record=await res.json()
  if(seq!==token)return
  d=record
  markDays()
  go(tick||d.metrics.test_day||d.metrics.split||d.history.find(r=>r.probe)?.t||160)
  if(url)URL.revokeObjectURL(url)
  url=URL.createObjectURL(new Blob([JSON.stringify(record)],{type:'application/json'}))
  $('download').href=url;$('download').download='nous-06-'+seed+'-'+mode+'-'+policy+'.json'
 }catch(e){if(token===seq)error(e)}
}
function openWorld(){load($('seed').value,$('case').value,$('policy').value)}
$('open').onclick=openWorld
$('seed').onkeydown=e=>{if(e.key==='Enter')openWorld()}
$('random').onclick=()=>load(Math.floor(Math.random()*1000000),$('case').value,$('policy').value)
for(const name of ['case','policy'])$(name).onchange=()=>load($('seed').value,$('case').value,$('policy').value,t)
$('seek').oninput=e=>go(+e.target.value)
$('chart').onclick=e=>{const r=$('chart').getBoundingClientRect();go(1+159*((e.clientX-r.left)*640/r.width-6)/628)}
$('earlier').onclick=()=>go(t-1)
$('later').onclick=()=>go(t+1)
$('reveal').onclick=()=>{$('outcome').hidden=!$('outcome').hidden;show('reveal',$('outcome').hidden?'Показать':'Скрыть')}
$('weight').oninput=revalue
$('reset').onclick=()=>{$('weight').value=3.5;revalue()}
$('group').onchange=matrix
$('clear').onclick=()=>{if(d){mask=0;design()}}
$('actual').onclick=()=>{if(d){mask=cur().end^cur().x;design()}}
$('usual').onclick=()=>{if(d){mask=cur().plain?.mask??(cur().end^cur().x);design()}}
$('paired').onclick=()=>load(42,'free','active',48)
$('two').onclick=()=>load(63007,'partial','active',123)
$('fail').onclick=()=>load(62000,'partial','active',160)
$('challenge').onclick=async()=>{await load(63007,'partial','active',123);$('clear').click()}
$('consequence').onclick=()=>{tab('story');load(63007,'partial','active',124)}
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>tab(b.dataset.tab)
function route(){
 const key=location.hash.slice(1)
 tab(['design','results'].includes(key)?key:'story')
 if(key==='design')$('challenge').click()
 else if(key==='pair')$('two').click()
 else if(key==='fail')$('fail').click()
 else if(key==='early')$('paired').click()
 else if(!d)load(42,'free','active',100)
}
window.addEventListener('hashchange',route)
Promise.all(['/results/experiment-06.json','/results/audit-06.json'].map(url=>fetch(url).then(r=>r.json()))).then(([a,b])=>results(a,b)).catch(error)
route()
