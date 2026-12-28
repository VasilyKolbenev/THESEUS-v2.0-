'use strict'
const $=id=>document.getElementById(id)
const text=(id,value)=>$(id).textContent=value
const html=(id,value)=>$(id).innerHTML=value
const pad=x=>String(x).padStart(2,'0')
const num=x=>pad(x+1)
const route=xs=>xs.map(num).join(' → ')
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:2})+'%'
const modes={dream:'После сна',replay:'Повтор дня',shuffle:'Вперемешку',rest:'Пауза',search:'Поиск по памяти'}
const colors=['#8cddf0','#ffd290','#c0f1a8','#d4b8ff']
const tint=i=>'<span class="tint" style="background:'+colors[i]+'">'+'АБВГ'[i]+'</span>'
const bars=(data,names,key)=>Object.entries(names).map(([k,name])=>{
 const x=data[k+key]
 return '<div class="barline"><span>'+name+'</span><i><b style="width:'+100*x+'%"></b></i><strong>'+pct(x)+'</strong></div>'
}).join('')
let data,night,part,trial,answers,link,loading=false
function plot(s,selected=-1){
 const points=[[36,129],[153,55],[270,147],[387,72],[504,121]]
 let trail='',labels='',circles=''
 const stars=Array.from({length:62},(_,i)=>'<circle cx="'+((i*121+9)%531)+'" cy="'+(5+(i*53+19)%174)+'" r="'+(i%4===0?1.4:.75)+'" fill="#e1fff9" opacity=".26"/>').join('')
 points.forEach(([x,y],j)=>{
   if(j<4){
    const c=colors[s.shades[j]]||'#ddd', [a,b]=points[j+1],u=(x+a)/2,v=(y+b)/2
    const width=j===selected?5:2
    trail+='<path d="M'+x+' '+y+' L'+a+' '+b+'" stroke="'+c+'" stroke-width="'+width+'" fill="none"/>'
    labels+='<rect x="'+(u-14)+'" y="'+(v-14)+'" height="28" width="28" rx="8" fill="'+c+'"/><text class="small" x="'+u+'" y="'+(v+6)+'">'+('АБВГ'[s.shades[j]]||'–')+'</text><text class="label" x="'+u+'" y="'+(v+35)+'">дв. '+(s.doors[j]+1)+'</text>'
   }
   const focus=selected>=0&&(j===selected||j===selected+1)
   circles+='<circle cx="'+x+'" cy="'+y+'" r="31" fill="#c6f5fe" opacity="'+(focus?.18:.055)+'"/><circle cx="'+x+'" cy="'+y+'" r="24" fill="#103038" stroke="'+(focus?'#dcffc3':'#82bcb8')+'" stroke-width="'+(focus?2.8:1.5)+'"/><text x="'+x+'" y="'+(y+7)+'">'+num(s.rooms[j])+'</text>'
 })
 return '<svg viewBox="0 0 540 190" role="img" aria-label="Маршрут '+route(s.rooms)+'. Фон '+(s.shades.map(x=>'АБВГ'[x]).join(' ')||'скрыт')+'">'+stars+trail+circles+labels+'</svg>'
}
function showNight(n,j=0){
 night=(n+data.dreams.length)%data.dreams.length
 part=j
 const s=data.dreams[night]
 $('step').value=night+1
 text('number','Сон '+num(night)+' / '+data.dreams.length)
 text('kind',s.fresh?'Днём такого маршрута не было':'Днём был точно такой путь')
 html('map',plot(s,j))
 text('novel','В этом мире '+data.dreams.filter(d=>d.fresh).length+' из 72 ночных сцен дают новые маршруты. Каждый шаг взят из одного из 144 дневных эпизодов.')
 text('donors','Дневных эпизодов в этой сцене — '+new Set(s.parents.map(p=>p[0])).size)
 html('fragments',s.parents.map(([p,t],i)=>'<button data-part="'+i+'" aria-pressed="'+(i===j)+'">'+tint(s.shades[i])+' '+route(s.rooms.slice(i,i+2))+'<small>Эпизод '+num(p)+' · шаг '+(t+1)+'</small></button>').join(''))
 const [p,t]=s.parents[j],r=data.real[p].rooms
 const marked=r.map((v,i)=>(i===t?'<mark>':'')+num(v)+(i===t+1?'</mark>':'')).join(' → ')
 html('source','Днём · эпизод '+num(p)+' · дверь '+(s.doors[j]+1)+'<strong>'+marked+'</strong>')
}
$('fragments').onclick=e=>{
 const b=e.target.closest('button')
 if(b){showNight(night,Number(b.dataset.part));$('fragments').children[part].focus({preventScroll:true})}
}
$('prev').onclick=()=>showNight(night-1)
$('next').onclick=()=>showNight(night+1)
$('step').oninput=e=>showNight(Number(e.target.value)-1)
function showTask(idx){
 $('task').value=idx
 const q=data.questions[idx]
 text('routeTitle',num(q.start)+' → '+num(q.goal)+' · минимум '+(q.best.length-1))
 html('comparison',Object.entries(modes).map(([key,title])=>{
   const r=q.routes[key], note=q.exact.includes(key)?'минимум':q.solved.includes(key)?'длиннее':'нет пути в таблице'
   return '<div class="walk"><span>'+note+'</span>'+title+'<strong>'+route(r)+'</strong></div>'
 }).join(''))
 text('transfer',q.seen?'Эта пара встретилась в ночной сцене.':'Ни в одном эпизоде дня или ночи эти комнаты не встречались в таком порядке. Ответ получен переносом связей.')
}
$('task').onchange=e=>showTask(Number(e.target.value))
function difference(){
 const n=data.questions.length
 for(let k=1;k<=n;k++){
  const i=(Number($('task').value)+k)%n,q=data.questions[i]
  if(q.exact.includes('replay')!==q.exact.includes('dream'))return showTask(i)
 }
}
$('difference').onclick=difference
function initTasks(){
 html('task',data.questions.map((q,i)=>'<option value="'+i+'">'+num(q.start)+' → '+num(q.goal)+'</option>').join(''))
 $('difference').disabled=!data.questions.some(q=>q.exact.includes('replay')!==q.exact.includes('dream'))
 const first=data.questions.findIndex(q=>!q.seen&&!q.exact.includes('replay')&&q.exact.includes('dream'))
 showTask(data.stats.seed===42?79:Math.max(first,0))
 text('total','Новых заданий — '+data.stats.tests)
 html('rates',bars(data.stats,modes,'_exact'))
}
function verdict(x){return x.vote===.5?'не различает':x.vote?'день':'фантазия'}
const guesses=()=>data.gallery[$('mode').value]
const pair=(k,i,actual)=>data.gallery[k].find(r=>r.pair===i&&r.actual===actual)
function quiz(i){
 trial=i%guesses().length
 const x=guesses()[trial]
 text('trial',num(trial)+' / '+guesses().length)
 html('guessMap',plot(x))
 $('outcome').hidden=true
 $('guess').hidden=false
 html('versus','')
 text('explain','Выбери ответ или открой решение. Кнопка «Показать ловушку» подберёт особенно убедительную фантазию.')
 text('points','Верных ответов '+answers.right+' из '+answers.total)
 const known=answers.past.get($('mode').value+'-'+trial)
 if(known!==undefined)reveal(known)
}
function reveal(v){
 const k=$('mode').value,x=guesses()[trial],key=k+'-'+trial
 let line=''
 if(v!==null){
   const ok=x.actual===v
   if(!answers.past.has(key)){answers.total++;answers.right+=Number(ok)}
   line=ok?'Ты угадал. ':'Ошибка. '
 }
 answers.past.set(key,v)
 text('points','Верных ответов '+answers.right+' из '+answers.total)
 $('guess').hidden=true
 $('outcome').hidden=false
 html('outcome',line+'Источник — <b>'+(x.actual?'день':'фантазия')+'</b>.<br>Ответ Nous — '+verdict(x)+'. Оценка сходства с днём '+pct(x.score)+'.')
 let items=[['День',pair(k,x.pair,true)],['Фантазия',pair(k,x.pair,false)]]
 if(k==='paired'||k==='smooth')items=[items[0],['Склейка',pair('paired',x.pair,false)],['Связный фон',pair('smooth',x.pair,false)]]
 html('versus',items.map(([name,r])=>'<div><b>'+name+'</b> · '+route(r.rooms)+'<br>'+(r.shades.map(tint).join('')||'Фон скрыт')+'<small>Nous — '+verdict(r)+' · сходство с днём '+pct(r.score)+'</small></div>').join(''))
 text('explain',({none:'Без фона Nous не получает признаков и отвечает ничьей.',clone:'Записи идентичны. Источник можно узнать только из внешнего журнала.',free:'Свободный сон собран ночью. Дневной эпизод взят для сравнения по номеру, пути могут различаться.'})[k]||'Во всех трёх случаях путь один. В последней версии мы имитируем дневные смены фона. Оценка Nous отражает эту подсказку и может обмануть.')
}
$('guess').onclick=e=>{const b=e.target.closest('button');if(b)reveal(b.id==='show'?null:b.dataset.vote==='1')}
$('again').onclick=()=>quiz(trial+1)
$('mode').onchange=()=>quiz(0)
$('trap').onclick=()=>{
 $('mode').value='smooth'
 const i=guesses().findIndex(r=>!r.actual&&r.vote===1&&pair('paired',r.pair,false).vote===0&&pair('paired',r.pair,true).vote===1)
 const j=data.stats.seed===42?guesses().findIndex(r=>!r.actual&&r.pair===9):i
 quiz(j<0?guesses().findIndex(r=>!r.actual):j)
 if($('outcome').hidden)reveal(null)
}
function results(a,b){
 html('primary',bars(a.means,modes,'_exact'))
 text('criterion','Порог выигрыша в 2 п. п. пройден против повтора дня, но не против перемешанных переходов. Особое преимущество связности по этому критерию не подтверждено.')
 html('recognition',bars(a.means,{free:'Свободный сон',paired:'Тот же путь',smooth:'Связный фон',none:'Без фона',clone:'Точная копия'},'_acc'))
 text('failure','Nous принял за день '+pct(a.means.smooth_fake)+' фантазий со связным фоном. При равном числе дневных и внутренних сцен случайная точность составляет 50%.')
 html('limits','<table><thead><tr><th>Шаги</th><th>Сон</th><th>Повтор</th><th>Смесь</th><th>Цикл</th></tr></thead><tbody>'+Object.entries(b.limits).map(([n,r])=>'<tr><td>'+n+'</td>'+['dream','replay','shuffle','cycle'].map(k=>'<td>'+pct(r.means[k])+'</td>').join('')+'</tr>').join('')+'</tbody></table>')
}
function tabs(){
 const page=location.hash.slice(1)
 const tab=['night','paths','memory','results'].includes(page)?page:'night'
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
 text('status','Nous собирает дневные эпизоды…')
 $('status').hidden=false
 try{
  const seed=Number($('seed').value)
  const [g,a,b]=await Promise.all([get('/dreams-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),get('/results/experiment-11.json'),get('/results/audit-11.json')])
  data=g
  answers={right:0,total:0,past:new Map()}
  showNight(0)
  initTasks()
  quiz(0)
  results(a,b)
  if(link)URL.revokeObjectURL(link)
  link=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=link
  $('download').download='nous-11-'+seed+'.json'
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
