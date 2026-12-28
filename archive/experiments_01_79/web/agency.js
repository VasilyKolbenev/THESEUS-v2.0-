'use strict'
const $=id=>document.getElementById(id)
const pct=x=>(100*x).toFixed(1).replace('.',',')+'%'
const arrow=x=>x===1?'→':'←'
const names={D:'Прямая связь',R:'Запись',M:'Зеркало'}
const statuses={unknown:'Собирает данные',linked:'Связь есть',lost:'Связь потеряна'}
const titles={active:'Поиск информации',original:'Проверка по таймеру',passive:'Всегда к цели'}
const rules={
 active:'Nous сам выбирает проверку, когда она может дать хотя бы 0,18 бита информации о механизме. Таймера нет.',
 original:'Исходный алгоритм проверяет связь каждые семь ходов и при недостаточной уверенности.',
 passive:'После разминки Nous всегда отдаёт команду к цели. Посмотрите, сможет ли он заметить подмену.'
}
let trial,series,timer,at=1,flags=[],ticket=0,objectUrl,loading=false
const log=()=>trial.history
const show=(id,value)=>{$(id).textContent=value}
const stop=()=>{clearInterval(timer);timer=null;show('play',trial&&at===log().length?'Повторить':'Запустить')}
function events(){
 const out=[]
 let waiting=false
 for(const [i,row] of log().entries()){
  if(i<trial.warmup)continue
  if(row.source!==log()[i-1].source){
   out.push({step:i+1,key:row.source,name:names[row.source]})
   waiting=row.source==='R'
  }
  if(waiting&&row.command!==row.cue){
   waiting=false
   out.push({step:i+1,key:'first',name:'Первая улика'})
  }
  if(row.event)out.push({step:i+1,key:row.event,name:row.event==='lost'?'Тревога':'Связь подтверждена'})
 }
 return out
}
function plot(){
 const data=log().slice(0,at)
 const coords=data.map((r,i)=>(3+6*i)+','+(6+102*r.external).toFixed(2))
 const parts=[]
 for(const [i,r] of data.entries()){
  if(r.source!=='D')parts.push('<rect x="'+(6*i)+'" width="6" height="114" fill="'+(r.source==='R'?'#eee7fa':'#f9edd4')+'"/>')
  if(r.command!==r.cue)parts.push('<rect x="'+(6*i+2)+'" y="115" width="2.5" height="7" fill="#314b4b"/>')
 }
 for(const y of [6,57,108])parts.push('<path d="M0 '+y+'h960" stroke="#d6e0da" stroke-dasharray="4 5"/>')
 const x=6*at-3
 parts.push('<polyline fill="none" stroke="#08755f" stroke-linejoin="round" stroke-width="2.8" vector-effect="non-scaling-stroke" points="'+coords.join(' ')+'"/>')
 parts.push('<path d="M'+x+' 0v115" stroke="#164f42" stroke-width="1.6" vector-effect="non-scaling-stroke"/>')
 $('chart').innerHTML=parts.join('')
}
function go(n){
 if(!trial)return
 at=Math.min(log().length,Math.max(1,n))
 const row=log()[at-1]
 $('position').value=at
 show('number',at)
 show('actual',names[row.source])
 show('reason',at<=trial.warmup?'Разминка':row.probing?'Проверка гипотез':'К цели')
 $('reason').className=row.probing?'probe':''
 for(const [id,key] of Object.entries({cue:'cue',cmd:'command',outcome:'outcome',directout:'direct_outcome',twin:'twin'}))show(id,arrow(row[key]))
 let desc=row.command===row.cue
  ?'Команда совпала с целью. При прямой связи и на записи движение получилось бы одинаковым.'
  :'Команда против цели. Прямая связь и запись дали бы разные движения. Для различения записи и зеркала нужна ещё команда к цели.'
 if(row.source==='R'&&row.command!==row.cue)desc='Nous направил точку против цели. Запись проигнорировала команду. Зеркало дало бы тот же результат на этой пробе.'
 if(row.source==='M')desc='Сейчас действует зеркало. Команда влияет на движение с обратным знаком. Случайные помехи по-прежнему возможны.'
 if(row.event==='lost'&&row.source!=='R')desc='Ложная тревога. Связь сохранилась, но несколько наблюдений поддержали гипотезу о записи.'
 if(row.event==='lost'&&row.source==='R')desc='Второй ход подряд вес записи не ниже 90%. Детектор объявил потерю связи. Физическое переключение могло произойти раньше.'
 if(row.event==='linked'&&at>trial.warmup)desc='Два хода подряд вероятность влияния не ниже 90%. Детектор снова подтверждает связь.'
 if(at<=trial.warmup)desc='Общая разминка. Все три стратегии сначала используют алгоритм первого опыта на прямом управлении.'
 show('interpret',desc)
 show('decision',statuses[row.status]);$('decision').className=row.status
 show('pct',pct(row.direct+row.mirror))
 $('weights').innerHTML=[['direct','Прямая'],['mirror','Зеркало'],['external','Запись']].map(([key,title])=>
  '<div class="w"><span>'+title+'</span><div><i style="width:'+100*row[key]+'%"></i></div><b>'+pct(row[key])+'</b></div>').join('')
 show('left',pct(row.left));show('right',pct(row.right))
 show('gain',row.gain===null?'Пассивная стратегия не выбирает проверочные действия.':
 'Максимальный ожидаемый прирост информации до хода — '+row.gain.toFixed(3).replace('.',',')+' бита.')
 plot()
 const alarm=log().slice(0,at).find(r=>r.onset)
 $('timing').hidden=!alarm
 if(alarm){
  const labels=alarm.onset.spans.map(([a,b])=>a===b?String(a):a+'–'+b)
  if(alarm.onset.no_change)labels.push('без отключения')
  const estimate=labels.join(', ')
  show('timing','Первая тревога на ходу '+alarm.step+'. Наиболее вероятное начало подмены по данным до тревоги — '+estimate+'. Расчёт предполагает одну смену прямой связи на запись. Это оценка, она может ошибаться.')
 }
 $('events').replaceChildren()
 for(const f of flags.filter(f=>f.step<=at)){
   const b=document.createElement('button')
   b.textContent=f.step+' · '+f.name;b.className=f.key+(at===f.step?' here':'')
   b.onclick=()=>{stop();go(f.step)}
   $('events').append(b)
 }
 if(!$('events').childElementCount)show('events',at<trial.warmup?'Разминка до 24-го хода.':'Пока нет переключений или новых подтверждений.')
 for(const id of ['step','jump','finish'])$(id).disabled=at===log().length
 for(const btn of document.querySelectorAll('#switches button'))btn.disabled=at<trial.warmup||at===log().length
 if(at===log().length)stop()
 else if(!timer)show('play','Запустить')
}
function benchmark(){
 if(!series)return
 const group=series[$('group').value].strategies
 const cell=(label,v)=>'<p>'+label+'<b>'+v+'</b></p>'
 $('matrix').innerHTML=['active','original','passive'].map(key=>{
   const r=group[key]
   return '<div class="cell '+(key===$('policy').value?'chosen':'')+'"><h3>'+titles[key]+'</h3><strong>'+r.by24+' / '+r.n+'</strong><em>заметил за 24 хода</em><hr>'+
    cell('За 48 ходов',r.loss.n)+cell('Медиана задержки',r.loss.median??'—')+cell('Полный цикл',r.recovery.n)+
    cell('Тревоги без подмены',r.false_steady)+cell('Тревоги в зеркале',r.false_mirror)+cell('Попадания в цель',pct(r.hits))+'</div>'
 }).join('')
}
function fail(err){stop();$('error').hidden=false;show('error',err.message)}
async function load(step,manual,notice=''){
 stop()
 const id=++ticket
 const seed=Number($('seed').value)
 if(!$('seed').value||!Number.isInteger(seed)||seed<0||seed>999999){loading=false;return fail(Error('Введите номер от 0 до 999999.'))}
 loading=true;$('error').hidden=true
 const mode=$('scenario').value
 const opt={seed,policy:$('policy').value,mode}
 if(mode==='manual')opt.manual=manual??(trial?.mode==='manual'?log().slice(trial.warmup).map(r=>r.source).join(''):'D'.repeat(136))
 try{
  const res=await fetch('/trial',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(opt)})
  if(!res.ok)throw Error('Не удалось получить историю. Проверьте номер и соединение с локальной лабораторией.')
  const fresh=await res.json()
  if(id!==ticket)return
  trial=fresh;flags=events()
  show('rule',rules[trial.policy]);show('exampleNote',notice)
  if(objectUrl)URL.revokeObjectURL(objectUrl)
  objectUrl=URL.createObjectURL(new Blob([JSON.stringify(trial,null,2)],{type:'application/json'}))
  $('download').href=objectUrl;$('download').download='nous-02-'+seed+'-'+trial.policy+'-'+mode+'.json'
  benchmark();go(step??(trial.start?trial.start-1:trial.warmup))
 }catch(err){if(id===ticket)fail(err)}
 finally{if(id===ticket)loading=false}
}
$('play').onclick=()=>{
 if(!trial||loading)return
 if(timer)return stop()
 if(at===log().length)go(1)
 show('play','Пауза')
 timer=setInterval(()=>go(at+1),360)
}
$('position').oninput=e=>{stop();go(Number(e.target.value))}
$('chart').onclick=e=>{const box=$('chart').getBoundingClientRect();stop();go(1+Math.floor((e.clientX-box.left)*160/box.width))}
$('step').onclick=()=>{stop();go(at+1)}
$('finish').onclick=()=>{stop();go(160)}
$('start').onclick=()=>{stop();go(1)}
$('jump').onclick=()=>{stop();go(flags.find(f=>f.step>at)?.step??160)}
$('policy').onchange=()=>load(at)
$('scenario').onchange=()=>load()
$('seed').onkeydown=e=>{if(e.key==='Enter')load()}
$('load').onclick=()=>load()
$('shuffle').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);load()}
$('group').onchange=benchmark
for(const button of document.querySelectorAll('#switches button'))button.onclick=()=>{
 if(!trial||loading||at<trial.warmup||at>=log().length)return
 const past=log().slice(trial.warmup,at).map(r=>r.source).join('')
 $('seed').value=trial.seed;$('policy').value=trial.policy;$('scenario').value='manual'
 load(at+1,past+button.dataset.code.repeat(log().length-at))
}
async function example(seed,policy,mode,n,note){
 $('seed').value=seed;$('policy').value=policy;$('scenario').value=mode
 await load(n,undefined,note)
 document.querySelector('.strip').scrollIntoView()
}
$('demo').onclick=()=>example(42,'active','replay',64,'Отключение на 47-м ходу, проба на 61-м, подтверждение на 64-м. После возврата на 95-м ходу связь распознана на 105-м.')
$('false').onclick=()=>example(20022,'active','steady',42,'В истории №20022 на 42-м ходу срабатывает детектор даже при сохранённой связи. Такая же тревога в парном опыте с записью не засчитывается.')
$('blind').onclick=()=>example(42,'passive','replay',94,'К концу подмены траектории с записью и прямой связью всё ещё идентичны. Пассивный наблюдатель не проверил альтернативное действие.')
fetch('/results/experiment-02.json').then(r=>r.json()).then(b=>{series=b;benchmark()}).catch(fail)
if(location.hash==='#42')load(64)
else load()
