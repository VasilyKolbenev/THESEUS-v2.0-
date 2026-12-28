'use strict'
const $=id=>document.getElementById(id)
const show=(id,val)=>{$(id).textContent=val}
const num=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:2})
const pct=f=>(100*f).toFixed(1).replace('.',',')+'%'
const fmt=x=>x.toFixed(3).replace('.',',')
const names=Object.fromEntries(Array.from($('condition').options,o=>[o.value,o.textContent]))
const forks=['combined','off','no_balance','moved','review']
let data,rows,frame=0,timer=null,seq=0,url,historyStats,branchId=0
const cache=new Map()
const label=i=>'ABCDEFGHIJK'[i%11]+(1+Math.floor(i/11))
const x=i=>25+50*(i%11), y=i=>25+50*Math.floor(i/11)
function stop(){
 clearInterval(timer);timer=null
 show('play',frame===5000?'Повторить':'Запустить')
}
function fail(e){
 stop();show('error',e.message);$('error').hidden=false
}
async function request(seed,condition){
 const key=seed+'/'+condition
 if(cache.has(key))return cache.get(key)
 const res=await fetch('/free-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed,condition})})
 if(!res.ok)throw Error('Не удалось получить историю. Проверьте номер мира и локальный сервер.')
 const d=await res.json()
 if(cache.size>=12)cache.delete(cache.keys().next().value)
 cache.set(key,d)
 return d
}
function prepare(){
 rows=data.history.map(r=>Object.fromEntries(data.fields.map((k,j)=>[k,r[j]])))
 historyStats=[]
 let e,c,m=0,sw=0,last=0,at=data.start
 const visited=new Set([at])
 for(let i=0;i<rows.length;i++){
  const r=rows[i]
  visited.add(r.cell)
  if(data.condition==='review'&&data.violations.includes(i+1)){e=undefined;c=undefined}
  if(r.observed===1)e=r.cell
  else if(e===r.cell)e=undefined
  if(r.observed===2)c=r.cell
  else if(c===r.cell)c=undefined
  if(r.observed){
   if(last&&last!==r.observed)sw++
   last=r.observed
  }
  if(r.cell!==at)m++
  at=r.cell
  historyStats.push({e,c,m,sw,n:visited.size})
 }
}
function graph(){
 const parts=['<path d="M0 80H1000" stroke="#9e7764" stroke-dasharray="4 5"/>']
 for(const [k,color] of [['charge','#bb8126'],['cooling','#2483af']]){
  const pts=[]
  for(let i=0;i<5000;i+=10){
   let total=0
   for(let j=i;j<i+10;j++)total+=rows[j][k]
   pts.push((1+i/5)+','+(105-total/10).toFixed(1))
  }
  parts.push('<polyline points="'+pts.join(' ')+'" fill="none" stroke="'+color+'" stroke-width="1.5" vector-effect="non-scaling-stroke"/>')
 }
 if(forks.slice(1).includes(data.condition))parts.push('<path d="M500 0V110" stroke="#133d35" stroke-width="2" stroke-dasharray="6 4"/>')
 $('trend').innerHTML=parts.join('')
}
function board(r,info){
 const truth=$('reveal').checked
 const count=Array(77).fill(0)
 count[data.start]++
 for(let j=0;j<frame;j++)count[rows[j].cell]++
 const e=truth?(data.relocation!==null&&frame>2500?data.relocation:data.charge):info.e
 const c=truth?data.cooling:info.c
 const svg=[]
 const path=[]
 for(const i of data.floor){
  const level=count[i] ? Math.min(.60,.17+.055*Math.log2(count[i])) : .04
  svg.push('<rect x="'+(x(i)-23)+'" y="'+(y(i)-23)+'" width="46" height="46" rx="8" fill="#6bbd9e" fill-opacity="'+level+'" stroke="#bcead3" stroke-opacity="'+(count[i] ? .14 : .25)+'" '+(count[i]?'':'stroke-dasharray="3 4"')+'><title>'+label(i)+' · посещений '+count[i]+'</title></rect>')
 }
 for(let j=Math.max(0,frame-33);j<frame;j++){
  const i=rows[j].cell
  path.push(x(i)+','+y(i))
 }
 svg.push('<polyline points="'+path.join(' ')+'" fill="none" stroke="#c6f0b0" stroke-opacity=".48" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
 for(const [i,symbol,color] of [[e,'ϟ','#ffd27b'],[c,'❄','#91dbff']]){
  if(i==null)continue
  svg.push('<rect x="'+(x(i)-21)+'" y="'+(y(i)-21)+'" width="42" height="42" fill="#123836" stroke="'+color+'" stroke-width="2" rx="8"/>')
  if(i===r.cell)svg.push('<path d="M'+(x(i)+9)+' '+(y(i)-17)+'h8v8z" fill="'+color+'"/>')
  else svg.push('<text x="'+x(i)+'" y="'+(y(i)+10)+'" font-size="29" font-family="Segoe UI Symbol, sans-serif" font-weight="600" fill="'+color+'" text-anchor="middle">'+symbol+'</text>')
 }
 svg.push('<path d="M'+x(r.goal)+' '+(y(r.goal)-19)+'l19 19 -19 19 -19 -19Z" stroke="#fff" stroke-width="1.7" fill="none"/>')
 svg.push('<circle cx="'+x(r.cell)+'" cy="'+y(r.cell)+'" r="13" fill="#c6f5a1" stroke="#0a302f" stroke-width="3"/><circle cx="'+x(r.cell)+'" cy="'+y(r.cell)+'" r="4" fill="#0a302f"/>')
 $('map').innerHTML=svg.join('')
}
function insight(r,prior){
 const shifted=frame>data.fork
 const p=(!shifted&&forks.includes(data.condition))?'combined':data.condition
 const empty=['still','off','chance'].includes(p)
 const moving=prior!==r.cell
 let event=''
 if(data.violations.includes(frame)){
  event=p==='review'?'Ожидание нарушено. Содержимое и новизна клеток оценены заново.':'Знакомая клетка изменилась. Обновлена только эта клетка.'
 }else if(r.observed)event=r.observed===1?'Заряд пополнен.':'Запас охлаждения пополнен.'
 else if(r.new)event='Первое наблюдение в текущей памяти.'
 if(frame===data.full)event='Все клетки карты изучены.'
 show('reason',moving?'Переход '+label(prior)+' → '+label(r.cell):'Ожидание в '+label(r.cell))
 const axis=r.command.findIndex(i=>i!==0)
 show('motor',axis<0?'—':'ABC'[axis]+(r.command[axis]>0?' +':' −'))
 let line='Выбор до хода — '+label(r.goal)+'. '
 if(empty)line=p==='chance'?'Решил случайный выбор. ':'При равенстве оценок остаётся на месте. '
 show('line',line+event)
 show('modeTag',moving?'Движение':'Покой')
 $('scores').innerHTML=[['Новизна',r.novelty],['Запасы',r.relief],['Выбор',r.options]].map(([t,v])=>'<div>'+t+'<b>'+fmt(v)+'</b></div>').join('')
 show('wait',empty?'Все варианты равноценны.':'С учётом пути '+fmt(r.utility)+' · если ждать '+fmt(r.wait))
}
function milestone(n,title){
 if(!n)return
 const b=document.createElement('button')
 b.textContent=num(n)+' · '+title
 b.dataset.n=n
 b.onclick=()=>{stop();go(n)}
 $('events').append(b)
}
function timeline(){
 $('events').replaceChildren()
 const m=data.metrics
 const markers=[]
 if(forks.slice(1).includes(data.condition)){
  markers.push([2500,'До развилки'],[2501,'Изменение'])
  if(data.violations[0])markers.push([data.violations[0],'Расхождение'])
  if(data.relocation!==null&&m.charge_after)markers.push([2500+m.charge_after,'Новая зарядка'])
 }else{
  if(m.first_charge)markers.push([m.first_charge,'Заряд'])
  if(m.first_cool)markers.push([m.first_cool,'Охлаждение'])
  if(data.full)markers.push([data.full,'Карта изучена'])
  if(data.last_move&&data.last_move<4000)markers.push([data.last_move,'Последний шаг'])
 }
 if(data.probe)markers.push([data.probe.turn,'Проверить решение'])
 markers.push([4001,'Последняя тысяча'])
 if(m.period)markers.push([5001-m.period,'Цикл '+m.period])
 for(const [n,t] of markers.sort((a,b)=>a[0]-b[0]))milestone(n,t)
 let last=m.period?'За последнюю тысячу ходов позиции повторялись с периодом '+m.period+'.':m.tail_moves?'За последнюю тысячу ходов перемещений — '+m.tail_moves+'. Точного цикла до 250 ходов нет.':'За последнюю тысячу ходов позиция не менялась.'
 show('summary','За весь опыт выполнено '+num(m.moves)+' перемещений. Оба запаса были не ниже 25 в '+pct(m.stable/5000)+' ходов. '+last+' График усреднён по 10 ходам.')
}
function outcome(){
 const p=data.probe
 const value=Number($('gauge').value)
 const [next,goal]=p.choices[value]
 show('gaugeValue',value)
 show('decision',next===p.cell?'Остаётся на месте в '+label(next)+'.':'Делает шаг в '+label(next)+'. Выбранная точка — '+label(goal)+'.')
}
$('gauge').oninput=outcome
$('original').onclick=()=>{$('gauge').value=data.probe.actual;outcome()}
function go(k){
 if(!data)return
 frame=Math.max(1,Math.min(5000,Math.round(k)))
 const r=rows[frame-1],s=historyStats[frame-1]
 const p=data.probe
 $('probe').hidden=!p||frame!==p.turn||!!timer
 if(!$('probe').hidden){
  show('situation','Ход '+num(frame)+'. Запас охлаждения равен '+p.actual+'. Сдвинь ползунок и проверь, куда агент направится дальше.')
  $('gauge').value=p.actual;outcome()
 }
 $('seek').value=frame
 show('counter',num(frame));show('e',r.charge);show('c',r.cooling)
 $('eBar').style.width=r.charge+'%';$('cBar').style.width=r.cooling+'%'
 show('visited',s.n+' / 61');show('steps',num(s.m));show('switches',s.sw)
 $('pointer').style.left=((frame-1)/4999*100)+'%'
 $('step').disabled=$('end').disabled=frame===5000
 for(const b of $('events').children)b.classList.toggle('active',+b.dataset.n===frame)
 board(r,s);insight(r,frame===1?data.start:rows[frame-2].cell)
 if(frame===5000)stop()
 else if(!timer)show('play','Запустить')
}
async function branches(){
 if(!data)return
 const b=++branchId
 const seed=data.seed
 $('branches').replaceChildren()
 for(const condition of forks){
  if(b!==branchId)return
  const d=await request(seed,condition)
  if(b!==branchId)return
  const m=d.metrics,el=document.createElement('div')
  el.className='branch'
  const value=(k,v)=>'<div><small>'+k+'</small><b>'+v+'</b></div>'
  const label=condition==='combined'?'Без изменений':names[condition]
  const found=m.charge_after?'ход '+num(2500+m.charge_after):'нет'
  el.innerHTML='<h3>'+label+'</h3>'+value('Движения',num(m.late_moves))+value('Запасы ≥ 25',pct(m.late_stable/2500))+value('Первая зарядка',found)
  const open=document.createElement('button');open.textContent='Смотреть'
  open.dataset.branch=condition
  open.onclick=()=>{$('condition').value=condition;tab('story');load(2500);window.scrollTo(0,0)}
  el.append(open);$('branches').append(el)
 }
}
function tab(name){
 stop()
 for(const b of document.querySelectorAll('[data-tab]')){
  const on=b.dataset.tab===name
  b.setAttribute('aria-pressed',String(on))
  $(b.dataset.tab).hidden=!on
 }
 if(name==='fork')branches().catch(fail)
 else branchId++
 history.replaceState(null,'',name==='story'?location.pathname:'#'+name)
}
for(const btn of document.querySelectorAll('[data-tab]'))btn.onclick=()=>tab(btn.dataset.tab)
function stats(main,extra){
 const group=main.strategies
 const cell=(title,v)=>'<p>'+title+'<b>'+v+'</b></p>'
 $('matrix').innerHTML=['combined','balance','curious','options','chance','still'].map(key=>{
   const r=group[key]
   return '<div class="cell"><h3>'+names[key]+'</h3><strong>'+pct(r.stable/5000)+'</strong><small>ходов с достаточными запасами</small><hr>'+
    cell('Перемещений',num(r.moves))+cell('Посещено клеток',num(r.visited))+cell('Смен источника',num(r.switches))+
    cell('Покой в конце',r.quiet+' из 50')+cell('Точный цикл в конце',r.periodic+' из 50')+'</div>'
 }).join('')
 show('ablation','В среднем за последние 2 500 ходов с тремя мотивами Nous совершил '+num(group.combined.late_moves)+' перемещения. При отключении регуляции запасов среднее упало до '+num(group.no_balance.late_moves)+'. Без всех мотивов при равенстве оценок он всегда ждал.')
 show('shift','После перемещения зарядки Nous нашёл её в '+group.moved.discovered_after+' мирах из 50. При неизменных условиях оба запаса были достаточны в '+pct(group.combined.late_stable/2500)+' ходов второй половины. После переноса — в '+pct(group.moved.late_stable/2500)+'.')
 show('recheck','На новых картах исходная версия нашла перенесённую зарядку в '+extra.base.found+' случаях из 50. При пересмотре памяти — в '+extra.review.found+'. Доля ходов с запасами не ниже 25 выросла с '+pct(extra.base.stable/2500)+' до '+pct(extra.review.stable/2500)+'.')
 show('cost','По времени с достаточными запасами пересмотр помог в '+extra.better+' мирах и ухудшил результат в '+extra.worse+'. В остальных двух изменений не было. Это дополнительное испытание на другой группе карт.')
}
async function load(step){
 stop()
 const id=++seq
 const seed=Number($('seed').value)
 if(!$('seed').value||!Number.isInteger(seed)||seed<0||seed>999999)return fail(Error('Введите номер от 0 до 999999.'))
 $('error').hidden=true
 const mode=$('condition').value
 try{
  const fresh=await request(seed,mode)
  if(id!==seq)return
  data=fresh;prepare();graph();timeline()
  if(url)URL.revokeObjectURL(url)
  url=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  $('download').href=url;$('download').download='nous-04-'+seed+'-'+mode+'.json'
  const checking=step==='check'&&data.probe
  go(checking?data.probe.turn:(typeof step==='number'?step:forks.slice(1).includes(mode)?2500:data.full??89))
  if(checking)$('probe').scrollIntoView({block:'center'})
  if(!$('fork').hidden)await branches()
 }catch(e){if(id===seq)fail(e)}
}
$('play').onclick=()=>{
 if(!data)return
 if(timer)return stop()
 if(frame===5000)go(1)
 show('play','Пауза')
 timer=setInterval(()=>go(frame+Number($('speed').value)),200)
}
$('step').onclick=()=>{stop();go(frame+1)}
$('start').onclick=()=>{stop();go(1)}
$('end').onclick=()=>{stop();go(5000)}
$('reveal').onchange=()=>go(frame)
$('seek').oninput=e=>{stop();go(+e.target.value)}
$('trend').onclick=e=>{stop();const rect=$('trend').getBoundingClientRect();go(1+4999*(e.clientX-rect.left)/rect.width)}
$('condition').onchange=()=>load(forks.slice(1).includes($('condition').value)?2500:frame)
$('open').onclick=()=>load()
$('seed').onkeydown=e=>{if(e.key==='Enter')load()}
$('shuffle').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);load()}
Promise.all(['/results/experiment-04.json','/results/audit-04.json'].map(url=>fetch(url).then(r=>r.json()))).then(([a,b])=>stats(a,b)).catch(fail)
function route(){
 const key=location.hash.slice(1)
 tab(['fork','results'].includes(key)?key:'story')
 if(key==='choice'){
  $('condition').value='combined';$('seed').value='42';load('check')
 }else if(!data)load()
}
window.addEventListener('hashchange',route)
route()
