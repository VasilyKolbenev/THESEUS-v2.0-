'use strict'
const $=id=>document.getElementById(id)
const num=(n,k=2)=>n.toLocaleString('ru-RU',{maximumFractionDigits:k})
const pct=n=>num(100*n)+'%'
const label=i=>String(i+1).padStart(2,'0')
const names=['Экономить','По памяти','С записью','Проверить']
const roles=['Как получатель','Как донор','Третий вариант','Изменили общее']
const colors=[1,3,2,0]
const numbers=Array.from({length:10},(_,i)=>i)
const slices=(v,col=names.map((_,i)=>i))=>v.map((n,i)=>n?'<span class="ink'+col[i]+'" style="flex:'+n+'"></span>':'').join('')
const options=numbers.map(j=>'<option value="'+j+'">№'+label(j)+'</option>').join('')
$('owner').innerHTML=$('donor').innerHTML=options
$('key').innerHTML=names.map((n,i)=>'<span><i class="ink'+i+'"></i>'+n+'</span>').join('')
let g,good,bad,stage=0,downloadURL,role=2,idx=0,bins,choices,same=0
function tab(){
 const name=['swap','results','mind'].includes(location.hash.slice(1))?location.hash.slice(1):'people'
 for(const b of document.querySelectorAll('nav button')){
  const on=name===b.dataset.tab
  b.setAttribute('aria-pressed',String(on))
  $(b.dataset.tab).hidden=!on
 }
}
for(const b of document.querySelectorAll('nav button')) b.onclick=()=>location.hash=b.dataset.tab
window.addEventListener('hashchange',tab)
function overview(){
 const s=g.stages[stage],hide=$('hide').checked
 $('times').innerHTML=g.stages.map((t,i)=>'<button data-t="'+i+'" aria-pressed="'+(i===stage)+'">'+num(t.t)+'</button>').join('')
 $('world').textContent='Группа '+g.stats.seed
 $('profiles').innerHTML='<div><b>№</b>'+numbers.slice(0,8).map(i=>'<span>'+label(i)+'</span>').join('')+'</div>'+s.actions.map((v,i)=>{
  let row='<div><span>'+label(i)+'</span>'
  for(let j=0;j<8;j++){
   const actions=v.slice(64*j,64*j+64)
   const counts=names.map((_,a)=>actions.filter(x=>x===a).length)
   const desc='Nous '+label(i)+', станция '+label(j)+' · '+counts.map((n,a)=>names[a]+' '+n).join(', ')
   row+='<i role="img" aria-label="'+desc+'" title="'+desc+'">'+slices(counts)+'</i>'
  }
  return row+'</div>'
 }).join('')
 $('rate').textContent=pct(hide?s.style:s.id)
 const grid=hide?s.masked:s.matrix
 const cell=j=>'<span>'+label(j)+'</span>'
 $('matrix').innerHTML='<span></span>'+numbers.map(cell).join('')+grid.map((r,i)=>cell(i)+r.map((v,j)=>{
  const desc=label(i)+' → '+label(j)+' · '+pct(v)
  return '<i role="img" aria-label="'+desc+'" title="'+desc+'" class="'+(v?(i===j?'hit':'miss')+(v<1?' tie':''):'')+'"></i>'
 }).join('')).join('')
 $('ties').textContent='При равном сходстве балл делится поровну. Случайный уровень — 10%.'
 $('distance').innerHTML='На десять копий приходится <b>'+s.unique+'</b> разных наборов ответов. В среднем две копии расходятся в <b>'+pct(s.spread)+'</b> решений.'
}
$('times').onclick=e=>{if(e.target.dataset.t){stage=Number(e.target.dataset.t);overview()}}
$('hide').onchange=overview
$('pair').onclick=()=>location.hash='swap'
const info={
 self:'Станции остались знакомыми. Получатель перенял опыт донора о том, как часто его подводила память.',
 world:'Меняем только опыт о том, как часто нужна защита. Оценка надёжности памяти остаётся прежней.',
 both:'Все рабочие оценки, счётчики и записи взяты у донора. Общий код детерминирован.',
 archive:'Подменён журнал событий. Оценки остались прежними, при выборе агент читает только их.',
 replay:'Пересчитываем оценки с нуля по событиям донора в его журнале.',
 reset:'Оба прогноза снова равны 50%. Получатель не помнит ни своих, ни чужих событий.'
}
function selectPair(a,d){
 $('owner').value=a
 $('donor').value=d
 swap()
}
function swap(){
 const a=+$('owner').value,d=+$('donor').value,k=$('kind').value
 for(const o of $('donor').options)o.disabled=+o.value===a
 for(const o of $('owner').options)o.disabled=+o.value===d
 const v=g.stages[0].actions,x=v[a],y=v[d]
 const z={self:g.mixed[a+'-'+d],world:g.mixed[d+'-'+a],archive:x,both:y,replay:y,reset:g.virgin}[k]
 choices=[x,y,z]
 bins=[[],[],[],[]]
 same=0
 x.forEach((v,i)=>{
  if(v===y[i]){same++;if(v!==z[i])bins[3].push(i)}
  else bins[v===z[i]?0:y[i]===z[i]?1:2].push(i)
 })
 const n=x.length-same
 $('swapTitle').textContent='До обмена разошлись в '+n+' из 512 решений'
 $('explain').textContent=info[k]
 $('ribbon').innerHTML=slices(bins.slice(0,3).map(b=>b.length),colors)
 $('outcomes').innerHTML=bins.map((b,i)=>'<button data-role="'+i+'" '+(b.length?'':'disabled')+'><span><i class="dot ink'+colors[i]+'"></i>'+roles[i]+'</span><b>'+b.length+'</b><span>'+((i===3?same:n)?pct(b.length/(i===3?same:n)):'—')+'</span></button>').join('')
 $('common').textContent='В четвёртой строке считаем отдельно те '+same+' случаев, в которых оба изначально ответили одинаково.'
 $('pairInfo').textContent=(d===g.matches[a]?'Эта пара выбрана случайно при запуске группы.':'Вы проверяете дополнительную пару вне случайной разбивки.')+' Перенос всегда начинается с исходного снимка.'
 role=[2,1,0,3].find(i=>bins[i].length)??-1
 idx=0
 example()
}
function costs([q,r],[c,b,s]){
 return [good[0]+q*(bad[0]-good[0]),good[c]+q*r*(bad[c]-good[c]),good[c+b],(1-q)*good[s]+q*((1-r)*good[s+c]+r*bad[s+c])]
}
function example(){
 const a=+$('owner').value,d=+$('donor').value,k=$('kind').value
 const list=role<0?[0]:bins[role],i=list[idx],slot=Math.floor(i/64),p=g.exam[i%64]
 const b=g.stages[0].estimates,x=b[a][slot],y=b[d][slot]
 const z={self:[x[0],y[1]],world:[y[0],x[1]],both:y,replay:y,archive:x,reset:[.5,.5]}[k]
 for(const btn of $('outcomes').children)btn.setAttribute('aria-pressed',String(+btn.dataset.role===role))
 $('question').textContent='Станция '+(slot+1)+' · '+(idx+1)+' из '+list.length
 $('prev').disabled=$('next').disabled=list.length<2
 $('prices').textContent='Задача №'+(i+1)+' из 512. Затраты на защиту '+p[0]+', на запись '+p[1]+', на проверку '+p[2]+'.'
 const rows=['Nous '+label(a),'Nous '+label(d),'После переноса']
 let table='<table><tr><th></th><th>'+label(a)+'</th><th>'+label(d)+'</th><th>Итог</th></tr>'
 const scores=[x,y,z].map(v=>costs(v,p))
 $('answers').innerHTML=[x,y,z].map(([q,r],j)=>'<div><div class="spread"><span>'+rows[j]+'</span><b>'+names[choices[j][i]]+'</b></div><small>Защита нужна · '+pct(q)+' &nbsp; Сбой · '+pct(r)+'</small></div>').join('')
 names.forEach((n,t)=>{
  table+='<tr><td>'+n+'</td>'+scores.map((v,j)=>'<td>'+(choices[j][i]===t?'<b>'+num(v[t],5)+'</b>':num(v[t],5))+'</td>').join('')+'</tr>'
 })
 $('math').innerHTML=table+'</table>Чем меньше ожидаемый дефицит к утру, тем лучше. Показаны округлённые значения. При точном равенстве побеждает первая строка.'
 $('why').textContent=role===2?'Изменение оценок привело к решению, которого не выбрал ни один из двух Nous.':role===3?'Оба изначально соглашались. После вмешательства решение изменилось.':role===-1?'В этой паре не нашлось изменений.':'В этом примере решение совпало с выбором '+(role?'донора.':'получателя.')
}
$('outcomes').onclick=e=>{const b=e.target.closest('button');if(b&&!b.disabled){role=+b.dataset.role;idx=0;example()}}
for(const id of ['kind','owner','donor'])$(id).onchange=swap
$('flip').onclick=()=>selectPair(+$('donor').value,+$('owner').value)
for(const [id,n] of [['next',1],['prev',-1]])$(id).onclick=()=>{const l=bins[role].length;idx=(idx+n+l)%l;example()}
function results(a,b){
 $('rates').innerHTML='<table><tr><th>Общие шаги</th><th>Узнали</th><th>Без станций</th><th>Разногласия</th></tr>'+a.stages.map(s=>'<tr><td>'+num(s.t)+'</td><td class="'+(s.id_pass?'passed':'')+'">'+pct(s.id[0])+'</td><td>'+pct(s.style[0])+'</td><td>'+pct(s.spread[0])+'</td></tr>').join('')+'</table>'
 const v=a.swaps.self,counts=[v.own,v.donor,v.third]
 $('share').innerHTML='<div class="mini">'+slices(counts,colors)+'</div>'+counts.map((n,i)=>'<div><span><i class="dot ink'+colors[i]+'"></i>'+roles[i]+'</span><b>'+num(n)+'</b><span>'+pct(n/v.contested)+'</span></div>').join('')
 $('disputed').textContent='Здесь только '+num(v.contested)+' ответов, где копии разошлись до вмешательства. Из оставшихся '+num(512*a.n*10-v.contested)+' согласованных решений ещё '+num(v.changed_common)+' поменялись. Обе стороны пары учитываются.'
 $('twins').textContent='Изменили один сигнал о сбое в конце раздельного опыта. Сразу различались '+b.twins.early+' пар из '+b.n+'. Через 8 192 общих шага при полной обратной связи расходились '+b.twins.full_twin+' пары. Если сбой можно заметить только при обращении к памяти, различались '+b.twins.active_twin+' пар. Достаточно одного разного ответа из 512.'
 const m=b.means
 $('control').textContent='У всех десяти копий доля расхождений в среднем составила '+pct(m.full_spread)+' при полной обратной связи, '+pct(m.active_spread)+' при выборочной и '+pct(m.yoked_spread)+' при таком же количестве наблюдений по расписанию другой копии. Дополнительного эффекта собственного выбора обнаружить не удалось.'
 $('shadow').textContent='Независимый расчёт совпал с Nous в '+num(b.numeric.total-a.shadow_errors)+' из '+num(b.numeric.total)+' случаев. В двух случаях исход менялся от порядка арифметических операций. При одинаковом порядке совпали все решения.'
}
async function read(path,settings){
 const r=await fetch(path,settings)
 if(!r.ok)throw Error('HTTP '+r.status)
 return r.json()
}
let cache
async function openGroup(seed){
 if(!Number.isInteger(seed)||seed<0||seed>999999){$('seed').reportValidity();return}
 $('error').hidden=true
 $('loading').hidden=false
 $('ready').hidden=$('download').hidden=true
 for(const id of ['open','random','seed'])$(id).disabled=true
 try{
  const [data,[study,audit]]=await Promise.all([
   read('/identity-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed})}),
   cache??=Promise.all(['experiment','audit'].map(s=>read('/results/'+s+'-08.json')))
  ])
  g=data.group;good=data.good;bad=data.bad
  $('seed').value=seed
  stage=0;$('hide').checked=false;$('kind').value='self'
  overview();selectPair(0,g.matches[0]);results(study,audit);tab()
  if(downloadURL)URL.revokeObjectURL(downloadURL)
  downloadURL=URL.createObjectURL(new Blob([JSON.stringify(g)],{type:'application/json'}))
  $('download').href=downloadURL;$('download').download='nous-08-'+seed+'.json'
  $('ready').hidden=$('download').hidden=false
 }catch(e){
  cache=null
  $('error').textContent='Не удалось рассчитать группу. Проверьте локальный сервер и нажмите «Открыть». '+e.message
  $('error').hidden=false
 }finally{
  $('loading').hidden=true
  for(const id of ['open','random','seed'])$(id).disabled=false
 }
}
$('open').onclick=()=>openGroup($('seed').valueAsNumber)
$('seed').onkeydown=e=>{if(e.key==='Enter')$('open').click()}
$('random').onclick=()=>openGroup(Math.floor(Math.random()*1000000))
$('restore').onclick=()=>openGroup(42)
tab()
openGroup(42)
