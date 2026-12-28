'use strict'
const $=id=>document.getElementById(id)
const show=(id,text)=>{$(id).textContent=text}
const pct=n=>(100*n).toFixed(1).replace('.',',')+'%'
const pct2=n=>(100*n).toFixed(2).replace('.',',')+'%'
const fmt=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:2})
const name=i=>'№'+String(i+1).padStart(2,'0')
const letters='ABCDE'
const word=p=>p==='*****'?'Без условий':p==='never'?'Защита недоступна':[...p].map((s,i)=>s==='*'?'':letters[i]+'='+s).filter(Boolean).join(' · ')
const keylist=r=>r.keys.length?r.keys.map(n=>'№'+(n+1)).join(' → '):'Без нажатий'
const bits=x=>Array.from({length:5},(_,i)=>(x>>i)&1).join(' ')
const total=rows=>rows.filter(r=>r.missed).length
const badge=(label,value,extra='')=>'<div class="result"><span>'+label+'</span><b>'+value+'</b><small>'+extra+'</small></div>'
const line=(label,value,caption='')=>'<div class="option"><div>'+label+'<small>'+caption+'</small></div><b>'+value+'</b></div>'
const risk=n=>'<span class="risk"><i style="width:'+Math.min(100,n*100)+'%"></i></span>'
const dot=rows=>'<div class="dots">'+rows.map(r=>'<i class="'+(r.missed?'miss':'ok')+'"></i>').join('')+'</div>'
const names={none:'Пропуск',note:'Запись',lesson:'Проверка'}
const amount=ops=>ops.filter(x=>x!=='none').length
const options=['own','pooled','swapped','present']
let a,b,person=0,cell=0,area=0,index=0,bx=0,visible=true,active='pair',custom,download,token=0
const forecastKey=()=>options.includes($('strategy').value)?$('strategy').value:'own'
const student=()=>a.students[person]
const plan=()=>$('strategy').value==='custom'?custom:student().plans[$('strategy').value]
const sample=(t,op)=>op==='note'?t.current:t.erased[person]?t.lost:op==='lesson'?t.studied:t.current
function selectButtons(id,selected,cb){
 const holder=$(id);holder.replaceChildren()
 for(let n=0;n<8;n++){
  const button=document.createElement('button');button.textContent=n+1
  button.setAttribute('aria-pressed',String(selected===n));button.onclick=()=>cb(n)
  holder.append(button)
 }
}
function outcome(title,r){return badge(title,keylist(r),r.missed?'Без защиты':'Защита сработала')}
function trace(){
 const t=a.topics[cell],f=student().forecast[forecastKey()][cell]
 const current=t.current[index],idle=sample(t,'none')[index],done=sample(t,plan()[cell])[index]
 selectButtons('possibilities',index,i=>{index=i;trace()})
 const info='<p>Вариант '+(index+1)+' · A–E утром <b>'+bits(t.inputs[index])+'</b>. До подготовки вероятность смены действия '+pct(f.changes[index])+', риск ошибки '+pct(f.errors[index])+'.</p>'
 $('trace').innerHTML=info+(visible?'<div class="cards">'+outcome('Сегодня',current)+outcome('Без подготовки',idle)+outcome('По плану',done)+'</div><p>Завтра без подготовки — '+(idle.missed?'потери':'защита')+'. По плану — '+(done.missed?'потери':'защита')+'.</p>':'')
}
function chooseCell(i){
 cell=i
 const t=a.topics[cell],f=student().forecast[forecastKey()][cell]
 const n=f.errors.indexOf(Math.max(...f.errors))
 index=Math.max(0,n)
 render()
}
function render(){
 if(!a)return
 const p=plan(),focus=forecastKey(),s=student()
 $('warning').hidden=true
 for(const i of [0,1])$('person'+i).setAttribute('aria-pressed',String(i===person))
 show('budget',amount(p)+' / 2 действия')
 const what={own:'личная история сбоев',pooled:'одна оценка для всех ячеек',swapped:'история сбоев другой копии',present:'забывание не учитывается'}
 show('prolog','Копия '+('AB'[person])+' · '+what[focus]+'. Выбери ячейку, чтобы разобрать решение.')
 const list=$('memory');list.replaceChildren()
 for(let i=0;i<8;i++){
  const row=document.createElement('button')
  row.setAttribute('aria-pressed',String(i===cell));row.className=p[i]!=='none'?'chosen':''
  const f=s.forecast[focus][i]
  row.innerHTML='<b>'+name(i)+'</b>'+risk(f.base)+'<span>'+pct(f.base)+'</span><em class="'+(p[i]==='none'?'':'on')+'">'+names[p[i]]+'</em>'
  row.onclick=()=>chooseCell(i)
  list.append(row)
 }
 const t=a.topics[cell],f=s.forecast[focus][cell],op=p[cell]
 show('focus','Ячейка '+name(cell));show('mode',names[op])
 show('reason','Копия '+('AB'[person])+'. Сбоев за 48 прошлых ночей — '+s.history[cell].filter(Boolean).length+'. В этом прогнозе риск потери доступа — '+pct(f.risk)+'.')
 $('ratesTomorrow').innerHTML=line('Без подготовки',pct(f.base),'Средний риск ошибки завтра')+line('Если записать',pct(f.note),'Сохранить текущие знания')+line('Если проверить',pct(f.lesson),'Пример '+bits(t.question)+' · результат можно забыть')
 show('intent','Сегодня изучено примеров — '+t.examples.length+'. Ведущая версия — «'+word(t.leading[0])+'».')
 for(const button of $('actions').children)button.setAttribute('aria-pressed',String(button.dataset.op===op))
 show('hide',visible?'Скрыть завтрашний результат':'Открыть завтрашний результат')
 $('actual').hidden=!visible
 const saved=t.erased[person]&&op==='note'
 const state=saved?'Сбой памяти. Запись сохранила знания.':t.erased[person]?'Доступ потерян. Остались общие знания.':'Доступ сохранён.'
 show('actual',state+' Ошибки в восьми ситуациях без подготовки — '+total(sample(t,'none'))+', по плану — '+total(sample(t,op))+'.')
 const idle=total(a.topics.flatMap(t=>sample(t,'none')))
 const final=total(a.topics.flatMap((t,i)=>sample(t,p[i])))
 const today=total(a.topics.flatMap(t=>t.current))
 $('counts').innerHTML=badge('Сегодня',today+' / 64')+badge('Без подготовки',visible?idle+' / 64':'Скрыто')+badge('По плану',visible?final+' / 64':'Скрыто')
 trace()
}
function setPerson(n){
 if(!a)return
 person=n
 if($('strategy').value==='custom')$('strategy').value='own'
 chooseCell(Math.max(0,plan().findIndex(op=>op!=='none')))
}
function manual(){
 if(!a)return
 custom=[...plan()]
 $('strategy').value='custom'
 render()
}
for(const btn of $('actions').children)btn.onclick=()=>{
 if(!a)return
 const next=[...plan()];next[cell]=btn.dataset.op
 if(amount(next)>2){show('warning','Оба действия заняты. Сначала выбери одну из занятых ячеек и нажми «Пропустить».');$('warning').hidden=false;return}
 custom=next;$('strategy').value='custom';render()
}
$('strategy').onchange=()=>{
 if(!a)return
 if($('strategy').value==='custom'&&!custom)custom=[...student().plans.own]
 chooseCell(Math.max(0,plan().findIndex(op=>op!=='none')))
}
$('custom').onclick=manual
$('person0').onclick=()=>setPerson(0);$('person1').onclick=()=>setPerson(1)
$('hide').onclick=()=>{visible=!visible;render()}
function answer(){
 const t=b.topics[area],method=$('method').value
 const before=t.results.fixed.scores[bx],after=t.results[method].scores[bx]
 selectButtons('examples',bx,n=>{bx=n;answer()})
 $('answer').innerHTML='<p>Вариант '+(bx+1)+' · A–E утром <b>'+bits(t.inputs[bx])+'</b>. Реальное условие «'+word(t.law)+'» открыто только наблюдателю.</p><div class="cards">'+outcome('Сегодня',before)+outcome('Завтра',after)+badge('Цена нажатий и пути',before.cost+' → '+after.cost)+'</div><p>Сегодня — '+(before.missed?'потери':'защита')+'. Завтра — '+(after.missed?'потери':'защита')+'.</p>'
}
function study(n){
 if(!b)return
 const method=$('method').value,op=b.plans[method]
 const changes=b.topics.map(t=>t.results.fixed.scores.findIndex((r,i)=>r.missed!==t.results[method].scores[i].missed))
 area=n??changes.findIndex(i=>i>=0)
 if(area<0)area=Number(Object.keys(op)[0]??0)
 bx=Math.max(0,changes[area])
 const list=$('learning');list.replaceChildren()
 show('studied',Object.keys(op).length+' / 2 проверки')
 for(const [i,t] of b.topics.entries()){
  const row=document.createElement('button')
  row.className='lesson';row.setAttribute('aria-pressed',String(i===area))
  const before=t.results.fixed.scores,after=t.results[method].scores
  row.innerHTML='<b>'+name(i)+'</b>'+dot(before)+'<span>→</span>'+dot(after)+'<em class="'+(op[i]!=null?'on':'')+'">'+(op[i]!=null?'Проба':'—')+'</em>'
  row.title='Ошибок до '+total(before)+', после '+total(after)
  row.onclick=()=>study(i);list.append(row)
 }
 const t=b.topics[area],q=op[area],out=t.results[method]
 show('area','Ячейка '+name(area))
 show('question',q==null?'Эту ячейку не проверяли.':'Проверка A–E '+bits(q)+'. Охлаждение к утру — '+out.response+'.')
 $('hypotheses').innerHTML=line('Лидировала версия',word(t.leading[0]))+line('После проверки',word(out.after[0]))+line('Ошибки в ячейке',total(t.results.fixed.scores)+' → '+total(out.scores))
 show('new','При обучении использовано '+t.examples.length+' примеров до вечерней подготовки. Восемь проверочных входов в них не входили.')
 show('studyScore','По всем ячейкам мира №'+b.seed+' ошибки изменились с '+b.metrics.fixed_errors+' до '+b.metrics[method+'_errors']+' из 64. Исправлено '+b.metrics[method+'_fixed']+', добавлено '+b.metrics[method+'_harm']+'.')
 answer()
}
$('method').onchange=()=>study()
function summary(m,n,s){
 const bars=(obj,items,max)=>items.map(([key,label,yes])=>'<div class="rateline '+(yes?'accent':'')+'"><span>'+label+'</span>'+risk(obj[key].rate/max)+'<b>'+pct2(obj[key].rate)+'</b></div>').join('')
 $('rates').innerHTML=bars(m.policies,[['today','Сегодня'],['idle','Завтра без подготовки'],['swapped','История другой копии'],['pooled','Средний риск'],['own','Свой прогноз',1]],.32)
 show('accuracy','В двух ячейках с самым высоким прогнозом риска было '+pct2(m.top)+' ошибок, в двух с самым низким — '+pct2(m.bottom)+'. С личной историей прогноз ошибки получил оценку Брайера '+m.forecasts.own.error.toFixed(3).replace('.',',')+', с чужой — '+m.forecasts.swapped.error.toFixed(3).replace('.',',')+'. Меньше означает точнее.')
 show('plans','Вечерние действия — '+m.notes+' записей и '+m.lessons+' проверка. Предотвращено '+m.prevented+' ошибок по сравнению с отсутствием подготовки. Среднее улучшение '+fmt(m.intervals.idle[0])+' п. п. Сегодняшний уровень не достигнут.')
 $('fixed').innerHTML=bars(n.methods,[['fixed','Сегодня'],['random','Случайные примеры'],['information','Самые информативные'],['previous','Прежний прогноз'],['lookahead','Прогноз всех вариантов',1]],.11)
 const z=n.methods.lookahead
 show('learningEffect','Подробный прогноз помог исправить '+z.fixed+' ошибки и добавил '+z.harm+'. Лучше стало на '+z.better+' картах из 80, хуже на '+z.worse+'. В остальных случаях число ошибок не изменилось.')
 show('energy','Точно определённых правил стало '+s.lookahead.exact+' вместо '+s.fixed.exact+' из 640. На действия во время испытаний ушло на '+pct(s.lookahead.energy/s.fixed.energy-1)+' больше заряда.')
}
const cache=new Map()
function fail(e){
 $('loading').hidden=true
 show('error',e.message);$('error').hidden=false
}
async function openWorld(seed,series,action){
 const mine=++token
 $('error').hidden=true
 if(seed===''||!Number.isInteger(+seed)||+seed<0||+seed>999999)return fail(Error('Введите целый номер мира от 0 до 999999.'))
 $('loading').hidden=false
 seed=Number(seed)
 $('seed').value=seed
 const key=series+'-'+seed
 try{
  if(!cache.has(key)){
   const res=await fetch('/future-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed,series})})
   if(!res.ok)throw Error('Не удалось получить историю. Проверь локальный сервер.')
   const value=await res.json()
   if(cache.size>=8)cache.delete(cache.keys().next().value)
   cache.set(key,value)
  }
  if(mine!==token)return
  const record=cache.get(key)
  if(series==='paired'){
   a=record;custom=null;visible=true
   if($('strategy').value==='custom')$('strategy').value='own'
   setPerson(person)
  }else{
   b=record
   if(action)$('method').value=action
   study()
  }
  if(download)URL.revokeObjectURL(download)
  download=URL.createObjectURL(new Blob([JSON.stringify(record)],{type:'application/json'}))
  $('download').href=download;$('download').download='nous-07-'+key+'.json'
  $('loading').hidden=true
 }catch(e){if(mine===token)fail(e)}
}
function tab(id,world){
 active=id
 for(const btn of document.querySelectorAll('nav button')){
  const on=btn.dataset.tab===id
  btn.setAttribute('aria-pressed',String(on))
  $(btn.dataset.tab).hidden=!on
 }
 $('download').hidden=document.querySelector('.identity').hidden=id==='results'
 history.replaceState(null,'',id==='pair'?location.pathname:'#'+id)
 if(id==='study')openWorld(world??b?.seed??65066,'checkpoint',world?'lookahead':null)
 else if(id==='pair')openWorld(world??a?.seed??42,'paired')
}
$('base').onclick=()=>{person=0;$('strategy').value='own';openWorld(42,'paired')}
$('learn').onclick=()=>openWorld(65066,'checkpoint','lookahead')
$('harm').onclick=()=>openWorld(65005,'checkpoint','lookahead')
$('open').onclick=()=>openWorld($('seed').value,active==='pair'?'paired':'checkpoint')
$('seed').onkeydown=e=>{if(e.key==='Enter')$('open').click()}
$('random').onclick=()=>openWorld(Math.floor(Math.random()*1000000),active==='pair'?'paired':'checkpoint')
for(const btn of document.querySelectorAll('nav button'))btn.onclick=()=>tab(btn.dataset.tab)
function route(){
 const key=location.hash.slice(1)
 if(key==='harm')tab('study',65005)
 else if(key==='study')tab('study',65066)
 else if(key==='results')tab('results')
 else{person=key==='twin'?1:0;$('strategy').value='own';tab('pair',42)}
}
window.addEventListener('hashchange',route)
Promise.all(['experiment','audit','transfer'].map(n=>fetch('/results/'+n+'-07.json').then(r=>r.json()))).then(data=>summary(...data)).catch(fail)
route()
