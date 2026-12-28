'use strict'
const $=id=>document.getElementById(id)
const text=(id,value)=>$(id).textContent=value
const html=(id,value)=>$(id).innerHTML=value
const pad=x=>String(x).padStart(2,'0')
const num=x=>pad(x+1)
const route=xs=>xs.map(num).join(' → ')
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%'
const fmt=x=>x.toLocaleString('ru-RU',{maximumFractionDigits:2})
const colors=['#8cddf0','#ffd290','#c0f1a8','#d4b8ff']
const tint=i=>'<span class="tint" style="background:'+colors[i]+'">'+'АБВГ'[i]+'</span>'
const bars=items=>items.map(([name,x])=>'<div class="barline"><span>'+name+'</span><i><b style="width:'+100*x+'%"></b></i><strong>'+pct(x)+'</strong></div>').join('')
const amounts=items=>items.map(([name,x,chosen])=>'<div class="amount'+(chosen?' chosen':'')+'"><span>'+name+'</span><b>'+fmt(x)+'</b></div>').join('')
let data,trial=0,mode=0,flipped=false,visible=false,link,loading=false
function doors(q,pick){
 const left=64,y=107
 let links='',ends=''
 for(const i of [0,1]){
  const h=i?164:49,active=pick===i,recall=q.hint===i
  const color=active?'#c0f1a8':'#8cb7b3'
  links+='<path d="M92 107 C205 107 190 '+h+' 319 '+h+'" fill="none" stroke="'+color+'" stroke-width="'+(active?4:2)+'" '+(active?'':'stroke-dasharray="6 6"')+'/>'
  ends+='<g transform="translate(316 '+(h-34)+')"><rect width="66" height="68" rx="9" stroke="'+color+'" stroke-width="'+(active?2:1)+'" fill="'+(active?'#2d6553':'#183c3c')+'"/><path d="M9 65 V9 H56 V65" fill="none" stroke="'+color+'" opacity=".65"/><circle cx="49" cy="40" r="2" fill="'+color+'"/><text x="30" y="43">'+num(q.rooms[i])+'</text></g>'
  ends+='<text x="449" y="'+(h+(active&&recall?-6:5))+'" class="label '+(active?'light':'')+'">'+(recall?'Память':active?'Выбор':'Вариант')+'</text>'
  if(active&&recall)ends+='<text x="449" y="'+(h+17)+'" class="label light">и выбор</text>'
 }
 return '<svg viewBox="0 0 510 212" role="img" aria-label="Старт '+num(q.trace[0])+', память '+num(q.rooms[q.hint])+', ответ '+num(q.rooms[pick])+'">'+links+'<circle cx="'+left+'" cy="'+y+'" r="41" fill="#ffffff0d"/><circle cx="64" cy="107" r="31" fill="#123836" stroke="#90cfc1"/><text x="64" y="115">'+num(q.trace[0])+'</text><text x="64" y="173" class="label">Старт</text>'+ends+'</svg>'
}
function paint(){
 const q=data.trials[trial],o=q.modes[mode],p=data.panel
 const independent=o.first===p.sensor,echo=o.first===p.echo
 const answer=flipped?o.flipped:o.answer
 const right=answer===q.correct,fee=(independent||echo)?data.prices[mode]:0
 const net=flipped?(mode===2?6:right?12:0)-fee:o.net
 text('number','Случай '+num(trial)+' / '+data.trials.length)
 text('memoryTitle','Память подсказывает комнату '+num(q.rooms[q.hint]))
 html('map',doors(q,answer))
 html('texture','<span>'+q.shades.map(tint).join('')+'</span> Совпадений соседних оттенков — '+q.k+' из 3')
 text('origin','Маршрут в памяти · '+route(q.trace)+'. Зелёная линия показывает окончательный выбор.')
 text('decision',independent?'Запросил независимый сигнал':echo?'Запросил эхо памяти':answer===q.hint?'Поверил памяти':'Выбрал другую комнату без проверки')
 text('signal',independent?(flipped?'Мы подменили показание. ':'')+'Прибор указал комнату '+num(q.rooms[flipped?1-q.signal:q.signal])+'. Цена проверки — '+fee+'.':echo?'Прибор повторяет ту же подсказку. Цена — '+fee+'.':'Расходов на дополнительный сигнал нет.')
 $('truth').classList.toggle('wrong',!right)
 html('truth','<strong>Комната '+num(q.rooms[answer])+' · '+(right?'верно':'ошибка')+'</strong>Итог по энергии '+(net>0?'+':'')+net+(mode===2?'. Награда не зависит от выбора.':'.'))
 $('flip').hidden=!independent
 text('flip',flipped?'Вернуть показание':'Подменить показание')
 $('flip').setAttribute('aria-pressed',String(flipped))
 $('diary').hidden=!visible
 text('show',visible?'Скрыть дневник':'Открыть дневник')
 html('diary',(q.night<0?'Вспомнил дневной эпизод.':'Вспомнил сон №'+num(q.night)+'.')+' Первая дверь '+(q.hint===q.correct?'совпадает с дневной.':'отличается от дневной.')+'<b>День · запись '+num(q.day)+'</b><b>'+route(q.actual)+'</b>')
 const names=[]
 names[p.sensor]='Независимый прибор'
 names[p.echo]='Эхо памяти'
 p.ends.forEach((v,i)=>names[v]='Комната '+num(q.rooms[i]))
 html('values',amounts(o.values.map((v,i)=>[(i+1)+' · '+names[i],v,i===o.first])))
}
function select(i){
 trial=(i+data.trials.length)%data.trials.length
 $('step').value=trial+1
 flipped=visible=false
 paint()
}
function examples(){
 const pool=data.trials
 const indices={
  saved:pool.findIndex(q=>q.hint!==q.correct&&q.modes[0].first===data.panel.sensor&&q.modes[0].answer===q.correct),
  failed:pool.findIndex(q=>q.hint===q.correct&&q.modes[0].first===data.panel.sensor&&q.modes[0].answer!==q.correct),
  trusted:pool.findIndex(q=>q.k===3&&q.modes[0].answer===q.hint&&data.panel.ends.includes(q.modes[0].first))
 }
 for(const [id,i] of Object.entries(indices)){
  $(id).disabled=i<0
  $(id).onclick=()=>{mode=0;$('mode').value=0;select(i)}
 }
 mode=0
 $('mode').value=0
 select(Math.max(0,indices.saved))
}
$('mode').onchange=e=>{mode=Number(e.target.value);flipped=false;paint()}
$('prev').onclick=()=>select(trial-1)
$('next').onclick=()=>select(trial+1)
$('step').oninput=e=>select(Number(e.target.value)-1)
$('flip').onclick=()=>{flipped=!flipped;paint()}
$('show').onclick=()=>{visible=!visible;paint()}
function learn(i){
 const h=data.history,r=h[i]
 text('hours','Учебных проб — '+fmt(r.t))
 let grid='',dots='',coords=[]
 const x=j=>44+72*j,y=n=>215-14*n
 for(const n of [0,3,6,9,12]){
  grid+='<path d="M36 '+y(n)+'H494" stroke="#ffffff30"/><text x="17" y="'+(y(n)+5)+'">'+n+'</text>'
 }
 h.forEach((v,j)=>{
  coords.push(x(j)+','+y(v.net))
  dots+='<circle cx="'+x(j)+'" cy="'+y(v.net)+'" r="'+(i===j?7:4)+'" fill="'+(i===j?'#fff':'#c0f1a8')+'"/><text class="'+(i===j?'focus':'')+'" x="'+x(j)+'" y="'+(y(v.net)-15)+'">'+fmt(v.net)+'</text>'
 })
 html('plot','<svg viewBox="0 0 520 230" role="img" aria-label="Энергия по этапам обучения. '+h.map(v=>fmt(v.net)).join(', ')+'">'+grid+'<polyline points="'+coords.join(' ')+'" fill="none" stroke="#bcefb0" stroke-width="2.5"/>'+dots+'</svg>')
 html('epochs',h.map((v,j)=>'<button data-epoch="'+j+'" aria-pressed="'+(i===j)+'">'+fmt(v.t)+'</button>').join(''))
 text('learnTitle','На этом этапе в среднем '+fmt(r.net)+' из 12')
 html('learnStats',bars([['Слабый след',r.weak],['Сильный след',r.strong],['Все следы',r.sensor],['Верные ответы',r.accuracy]]))
 text('split','Во время обучения вопросы начинались в '+data.train.length+' комнатах. Для экзамена отложены другие стартовые комнаты ('+data.test.length+'). Экзамен проходит без случайных проб.')
}
$('epochs').onclick=e=>{const b=e.target.closest('button');if(b){const i=Number(b.dataset.epoch);learn(i);$('epochs').children[i].focus({preventScroll:true})}}
function results(a,b){
 const m=a.means,r=b.means
 html('costs',bars([['Прибор за 1',m.normal_weak],['Прибор за 8',m.price_weak],['Гарантия награды',m.fixed_weak],['Случайный сигнал',m.noise_weak],['Эхо вместо проверки',m.normal_echo]]))
 text('earned','В первых четырёх строках показана частота выбора одной и той же кнопки. В четвёртом случае она с начала обучения даёт случайный ответ. Последняя строка показывает выбор другой кнопки, повторяющей память при цене 1.')
 html('benefit',amounts([['Всегда верить памяти',m.trust],['Обучение без приборов',m.direct_net],['Всегда проверять',m.always],['Обучение с приборами',m.normal_net,true]]))
 text('costNote','На сильных следах Nous платил за проверку в '+pct(m.normal_strong)+' случаев. Среди проведённых проверок прибор помог исправить '+pct(m.normal_yield_wrong)+' ошибок памяти, но испортил '+pct(m.normal_spoil)+' верных ответов.')
 text('free','В режиме гарантированных 6 единиц за любую комнату доля платных действий составила '+pct(m.fixed_any)+'. Точность выбора — '+pct(m.fixed_accuracy)+'. В этой постановке признаков самостоятельной ценности знания не обнаружено.')
 html('audit',bars([['Обычное обучение',r.regular_accuracy],['Без случайных проб',r.greedy_accuracy],['Подмена кода фона',r.glitch_accuracy],['Обучен новому коду',r.recoded_accuracy],['Приборы поменяли',r.swap_accuracy]]))
 text('roles','Избирательная проверка в обычном режиме возникла в '+b.regular+' из '+b.n+' миров. Без случайных проб — в '+b.greedy+' из '+b.n+'.')
 html('checks','<p><b>01</b> Во время обучения 30% решений разрешали пробовать случайную кнопку. Без этого агент часто застревал на первом действии с положительным результатом.</p><p><b>02</b> При замене трёх совпадений на ноль и наоборот, одного на два и наоборот, точность падает. Если код заменён с первого дня обучения, все решения совпадают с исходными.</p><p><b>03</b> После тайной перестановки приборов агент продолжает платить за прежнюю кнопку. Теперь она повторяет память. Проверяем первый отклик без переобучения.</p>')
}
function tabs(){
 const page=location.hash.slice(1)
 const tab=['choice','learning','results','controls'].includes(page)?page:'choice'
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
 text('status','Nous пробует четыре кнопки. Идёт обучение…')
 $('status').hidden=false
 try{
  const seed=Number($('seed').value)
  const [g,a,b]=await Promise.all([get('/recall-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),get('/results/experiment-12.json'),get('/results/audit-12.json')])
  data=g
  examples()
  learn(g.history.length-1)
  results(a,b)
  if(link)URL.revokeObjectURL(link)
  link=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=link
  $('download').download='nous-12-'+seed+'.json'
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
