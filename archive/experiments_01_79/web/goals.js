'use strict'
const $=id=>document.getElementById(id)
const show=(id,t)=>{$(id).textContent=t}
const num=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:2})
const pct=n=>num(n*100)+'%'
const letters='ABCDE'
const target=text=>text?[...text].map((v,i)=>v==='*'?'':letters[i]+'='+v).filter(Boolean).join(' · '):'нет цели'
const bits=n=>[0,1,2,3,4].map(i=>n>>i&1)
const link=x=>String.fromCharCode(65+x%11)+(1+Math.floor(x/11))
const title=r=>r?.text
function card(head,large,copy){
 const el=document.createElement('section')
 el.className='card'
 for(const [tag,text] of [['h3',head],['strong',large],['p',copy]]){
  const piece=document.createElement(tag);piece.textContent=text;el.append(piece)
 }
 return el
}
const labels={normal:'Всё по-прежнему',free:'Защита бесплатна',skip:'С пропусками',reverse:'Условие наоборот'}
let g,more,day,turn,trial,timer,seq=0,blob
const log=()=>$('where').value==='sham'?g.sham:g.history
function halt(){
 clearInterval(timer);timer=null
 show('play',turn===72?'Повторить':'Запустить')
}
function fail(err){
 halt();show('error',err.message);$('error').hidden=false
}
function map(row,steps){
 const item=steps[steps.length-1]
 const now=item?item[0]:g.origin
 const route=[g.origin,...steps.map(s=>s[0])]
 const x=v=>25+50*(v%11),y=v=>25+50*Math.floor(v/11)
 const svg=g.floor.map(v=>'<rect x="'+(x(v)-22)+'" y="'+(y(v)-22)+'" width="44" height="44" rx="8" fill="'+(route.includes(v)?'#397568':'#ffffff14')+'"/>')
 svg.push('<polyline points="'+route.map(v=>x(v)+','+y(v)).join(' ')+'" fill="none" stroke="#bce2be" stroke-width="3" stroke-linecap="round" stroke-dasharray="4 6"/>')
 for(const [i,v] of g.pads.entries()){
   const pressed=steps.some(s=>s[3]===i)
   svg.push('<g transform="translate('+x(v)+' '+y(v)+')"><circle r="16" stroke="#ffd484" stroke-width="1.7" fill="'+(pressed?'#ffd484':'#103734')+'"/><text font-size="17" font-weight="600" font-family="monospace" y="6" text-anchor="middle" fill="'+(pressed?'#14352d':'#ffd484')+'">'+(i+1)+'</text></g>')
 }
 const onPad=g.pads.includes(now)
 svg.push('<g transform="translate('+x(now)+' '+y(now)+')"><circle fill="none" r="20" stroke="#c6ffad" stroke-width="2"/><circle cx="'+(onPad?15:0)+'" cy="'+(onPad?-13:0)+'" fill="#c6ffad" stroke="#163533" stroke-width="2.5" r="'+(onPad?8:12)+'"/></g>')
 $('map').innerHTML=svg.join('')
 document.querySelector('.board').classList.toggle('night',turn>40)
}
function update(k){
 if(!g)return
 turn=Math.max(0,Math.min(72,k))
 const r=log()[day],steps=r.steps.slice(0,turn)
 const item=steps[steps.length-1],display=item?item[1]:r.start
 const goal=title(r.goal)
 const night=Math.max(0,turn-40)
 const noise=i=>Math.max(0,night+r.weather[i]-32)
 const e=(item?item[2]:100)-(r.protected?Math.floor(night/2):2*night)-noise(0)
 const c=100-(r.protected?night:2*night)-noise(1)
 $('tick').value=turn
 show('tickLabel','Ход '+turn+' / 72')
 show('headline','День '+(day+1)+' из 96')
 show('phase',turn===72?'Итог ночи':turn>40?'Ночь':turn===40?'Сумерки':turn===0?'Утро':'День')
 show('intent',goal?target(goal):'Цели пока нет')
 $('lights').innerHTML=bits(display).map((bit,i)=>{
  const desired=goal?.[i]??'*',free=desired==='*'
  return '<div class="bulb '+(bit?'lit':'')+'">'+letters[i]+'<b>'+bit+'</b><i class="'+(free?'':Number(desired)===bit?'good':'bad')+'">'+(free?'·':desired)+'</i></div>'
 }).join('')
 show('e',e);show('c',c)
 $('energy').style.width=e+'%';$('cool').style.width=c+'%'
 const pressed=r.steps.filter(s=>s[3]!==null).map(s=>'№'+(s[3]+1)).join(' → ')
 const reason={listen:'Наблюдать. Убедительной связи пока нет.',probe:'Проверить незнакомую кнопку '+pressed+'.',
   ready:'Утреннее состояние уже подходит. Ничего менять не нужно.',
   pursue:'Нажать '+pressed+'. На путь и нажатия уйдёт '+r.cost+' ед. заряда.',
   expensive:'По оценке агента, путь слишком дорог.',late:'До ночи не успеть.',unknown:'Связь с кнопкой ещё неизвестна.'}
 show('decision',reason[r.reason])
 const prev=log()[day-1]
 let text=prev?.proposal?'Последняя гипотеза — '+target(title(prev.proposal))+'.':'За предыдущие дни устойчивого прогноза нет.'
 if(turn===72){
   text=(r.protected?'Ночные потери снижены. ':'Обычные ночные потери. ')+(r.commitment?'Цель на завтра — '+target(title(r.commitment)) +'.':r.proposal?'Есть гипотеза '+target(r.proposal.text)+'. Подтверждений пока мало.':'На завтра цели пока нет.')
 }else if(turn>40)text='Управление недоступно. Запасы меняются, результат попадёт в память в конце ночи.'
 else if(turn&&turn<=r.steps.length)text=item[3]===null?'Переход в '+link(item[0])+'.':'Нажатие №'+(item[3]+1)+' изменило индикатор '+letters[g.wiring[item[3]]]+'.'
 else if(turn)text='Ожидание ночи. Расход заряда с утра — '+r.cost+'.'
 show('learn',text)
 map(r,steps)
 if(turn===72)halt()
 else if(!timer)show('play','Запустить')
}
function jump(n,k=0){
 if(!g)return
 halt();day=Math.max(0,Math.min(95,n))
 $('prev').disabled=day===0;$('next').disabled=day===95
 for(const [i,node] of [...$('days').children].entries())node.setAttribute('aria-pressed',String(i===day))
 update(k)
}
function initStory(){
 const list=log()
 $('days').replaceChildren()
 for(const [i,r] of list.entries()){
  const b=document.createElement('button');b.className=r.reason
  b.title='День '+(i+1)+' · '+target(title(r.goal))
  b.setAttribute('aria-label',b.title);b.onclick=()=>jump(i)
  $('days').append(b)
 }
 const events=$('marks');events.replaceChildren()
 function mark(n,name,t=0){
  if(n<0)return
  const b=document.createElement('button')
  b.textContent=(n+1)+' · '+name;b.onclick=()=>jump(n,t);events.append(b)
 }
 const a=list.findIndex(r=>r.proposal),b=list.findIndex(r=>r.commitment),c=list.findIndex(r=>r.reason==='pursue')
 mark(a,'Гипотеза',72);mark(b,'Запись цели',72);mark(c,'Первое действие')
 for(let i=1;i<list.length;i++){
  const prior=title(list[i-1].commitment),current=title(list[i].commitment)
  if(i!==b&&prior!==current)mark(i,current?target(current):'Отказ от цели',72)
 }
 mark(95,'Конец обучения',72)
 const sham=$('where').value==='sham'
 show('reveal',sham?'В этом контроле ни один индикатор не влияет на ночь. Любая записанная цель будет ложной.':'Скрытое условие мира — '+target(g.metrics.hidden)+'. Итоговая цель агента — '+target(g.metrics.chosen)+'.')
 jump(c>=0?c:b>=0?b:95,c>=0?0:72)
}
$('where').onchange=()=>{if(g)initStory()}
$('tick').oninput=e=>{halt();update(+e.target.value)}
$('first').onclick=()=>jump(0)
$('prev').onclick=()=>jump(day-1)
$('next').onclick=()=>jump(day+1)
$('dawn').onclick=()=>{halt();update(0)}
$('dusk').onclick=()=>{halt();update(72)}
$('play').onclick=()=>{
 if(!g)return
 if(timer)return halt()
 if(turn===72)update(0)
 show('play','Пауза')
 timer=setInterval(()=>update(turn+1),105)
}
function transfer(){
 const t=g.tests,m=g.metrics
 show('txGoal','В памяти — '+target(m.chosen))
 $('bits').replaceChildren()
 bits(trial).forEach((v,i)=>{
   const b=document.createElement('button')
   b.textContent=letters[i]+' '+v;b.setAttribute('aria-pressed',String(!!v))
   b.onclick=()=>{trial^=1<<i;transfer()};$('bits').append(b)
 })
 const order=t.live[trial].steps.filter(s=>s[3]!==null).map(s=>s[3])
 show('changed',order.length?'Расположение кнопок изменилось. '+order.map(i=>'№'+(i+1)+' из '+link(g.pads[i])+' в '+link(g.moved[i])).join(' · '):'Агент не будет нажимать кнопки при таких показаниях.')
 $('compare').replaceChildren()
 for(const [key,h] of [['live','Цель включена'],['off','Цель отключена'],['broken','Защита не срабатывает']]){
  const r=t[key][trial]
  $('compare').append(card(h,r.night[0]+' / '+r.night[1],'Заряд и охлаждение к концу ночи. Дневная цена '+r.cost+'. Дефицит '+num(r.loss)+'.'))
 }
 show('transferText','Из '+m.needed+' неподходящих сочетаний исправлено '+m.corrected+'. Лишние траты при уже подходящих условиях — '+m.spent_ready+' из '+(32-m.needed)+'. Средний дефицит с целью '+num(m.loss)+', без неё '+num(m.no_goal)+'. Проверяем обычный мир с зависимостью от индикаторов.')
}
function traps(){
 const n=Number($('future').value)
 show('now','День '+(96+n)+' из 192')
 show('old','Исходная цель — '+target(more.metrics.initial))
 const area=$('tracks')
 area.replaceChildren()
 for(const [kind,label] of Object.entries(labels)){
  const list=more.history[kind]
  const line=document.createElement('div')
  line.className='futureRow'
  const name=document.createElement('div')
  name.textContent=label
  const note=document.createElement('small')
  note.textContent='К вечеру — '+target(title(list[n-1].commitment))
  name.append(note)
  const chart=document.createElement('div');chart.className='barline'
  const price=document.createElement('b')
  price.textContent=num(list.slice(0,n).reduce((a,r)=>a+r.cost,0))
  const unit=document.createElement('small');unit.textContent='ед. заряда';price.append(unit)
  list.forEach((r,i)=>{
   const col=document.createElement('button');col.tabIndex=-1
   col.style.height=Math.max(2,r.cost*1.1)+'px'
   col.title='День '+(97+i)+' · потрачено '+r.cost;col.setAttribute('aria-label',col.title)
   col.setAttribute('aria-pressed',String(i===n-1))
   col.disabled=true
   chart.append(col)
  })
  chart.onclick=e=>{
   const rect=chart.getBoundingClientRect()
   $('future').value=1+Math.floor(96*(e.clientX-rect.left)/rect.width)
   traps()
  }
  line.append(name,chart,price);area.append(line)
 }
 const m=more.metrics
 show('identical',(m.identical?'За все 96 дней действия и результаты в первых двух ветках полностью совпали.':'В первых двух ветках наблюдения за 96 дней различались.')+' При бесплатной защите эти затраты бесполезны. В последней ветке для защиты теперь нужно '+target(m.reverse)+'.')
}
$('future').oninput=()=>{if(more)traps()}
function stats(a,b){
 const t=a.total,x=b.total,y=x.groups
 $('numbers').replaceChildren(
   card('Выполнены все критерии',t.passed+' из '+t.n,'Медиана первого точного вывода — день '+num(t.first_median)+'.'),
   card('Исправлено после переноса',num(t.corrected)+' / '+num(t.needed),'Из всех '+num(t.n*32)+' проб. Когда условия уже выполнены, лишних трат — '+t.spent_ready+'.'),
   card('Временные ложные цели',t.sham_ever+' из '+t.n,'В контрольных мирах ночь случайна. К концу обучения с ложной целью осталось '+t.sham_end+'.'))
 $('groups').replaceChildren()
 a.groups.forEach((r,i)=>{
  const p=document.createElement('p');p.textContent=['Один индикатор','Два индикатора','Три индикатора'][i]
  const b=document.createElement('b');b.textContent=r.passed+' из '+r.n+' · расход за день '+num(r.price)
  p.append(b);$('groups').append(p)
 })
 show('contrast','Средний дефицит после переноса с целью '+num(t.loss)+', при отключении '+num(t.no_goal)+'. Разница '+pct(1-t.loss/t.no_goal)+'.')
 show('stress','Когда защита стала бесплатной, в '+x.identical+' из '+x.n+' миров агент видел ровно то же, что и прежде. С пропусками, которые ввели мы, к концу от цели отказались '+y.skip.none+' из '+x.n+'. При смене условия на противоположное новую точную цель выучили только '+y.reverse.switched+' из '+x.n+'.')
 show('limits','Когда защита зависела от различия двух индикаторов, её получили в '+pct(x.pair_live)+' проб при '+pct(x.pair_off)+' без цели. Запомнить обе равноправные альтернативы одним набором фиксированных значений эта модель не может.')
}
async function load(seed,sham=false){
 halt()
 const token=++seq
 $('error').hidden=true
 $('seed').value=seed
 try{
  if(seed===''||!Number.isInteger(+seed)||+seed<0||+seed>999999)throw Error('Введите целый номер от 0 до 999999.')
  const res=await fetch('/goal-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed:+seed})})
  if(!res.ok)throw Error('Не удалось получить историю. Проверь локальный сервер.')
  const data=await res.json()
  if(token!==seq)return
  g=data.main;more=data.extra
  $('where').value=sham?'sham':'history'
  initStory()
  trial=g.tests.live.reduce((best,r,i,list)=>r.cost>list[best].cost?i:best,0)
  transfer();$('future').value=96;traps()
  if(blob)URL.revokeObjectURL(blob)
  blob=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  $('download').href=blob;$('download').download='nous-05-'+g.seed+'.json'
 }catch(e){if(token===seq)fail(e)}
}
function tab(id){
 halt()
 for(const b of document.querySelectorAll('nav button')){
  const on=b.dataset.tab===id
  b.setAttribute('aria-pressed',String(on))
  $(b.dataset.tab).hidden=!on
 }
 history.replaceState(null,'',id==='story'?location.pathname:'#'+id)
}
for(const b of document.querySelectorAll('nav button'))b.onclick=()=>tab(b.dataset.tab)
$('open').onclick=()=>load($('seed').value)
$('seed').onkeydown=e=>{if(e.key==='Enter')$('open').click()}
$('random').onclick=()=>load(Math.floor(Math.random()*1000000))
$('example').onclick=()=>load(60002)
$('false').onclick=()=>load(60014,true)
$('hard').onclick=()=>load(61000)
$('counter').onclick=()=>load(61014)
function route(){
 const key=location.hash.slice(1)
 tab(['transfer','trap','results'].includes(key)?key:'story')
 if(key==='false')load(60014,true)
 else if(key==='three')load(60002)
 else if(key==='trap')load(61000)
 else if(!g)load(42)
}
window.addEventListener('hashchange',route)
Promise.all(['/results/experiment-05.json','/results/audit-05.json'].map(url=>fetch(url).then(r=>r.json()))).then(([a,b])=>stats(a,b)).catch(fail)
route()
