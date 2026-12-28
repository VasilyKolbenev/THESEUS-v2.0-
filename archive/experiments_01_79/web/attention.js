'use strict'
const $=id=>document.getElementById(id)
const num=(n,k=2)=>n.toLocaleString('ru-RU',{maximumFractionDigits:k})
const pct=n=>num(n*100,2)+'%'
const tag=i=>String(i+1).padStart(2,'0')
const icons=['●','▲','◆']
const modes={trained:'Все пути открыты',amnesia:'Нет записи метки',record:'Закрыт вход в план',closed:'Нет передачи',sleep:'Сон с обучением',pause:'Полная пауза',blind:'Без контекста',mean:'Среднее шести',random:'Случайный выбор'}
const stamps=[[1,'Начало'],[128,'До смены'],[129,'Новые каналы'],[241,'Начало опыта'],[257,'Вторая смена'],[336,'Перед выходом'],[337,'Пробуждение'],[400,'Финал']]
const tabs=['work','sleep','memory','results']
const archiveModes=['trained','amnesia','record','closed']
const bar=(n,v,t=pct(v))=>'<div class="barline"><span>'+n+'</span><i><b style="width:'+100*v+'%"></b></i><strong>'+t+'</strong></div>'
const decision=r=>r.act==='note'?'Резерв для тела '+tag(r.plan):r.act==='move'?'Смена станции':r.act==='wait'?'Без резерва':'Плана нет'
const table=(heads,rows)=>'<table><thead><tr>'+heads.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(v=>'<tr>'+v.map(s=>'<td>'+s+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
const bars=r=>r.risks?r.risks.map((v,i)=>bar('Тело '+tag(i),v)).join(''):''
let timer,download,stats,contextKey,token=0,base={},view='work'
function halt(){clearInterval(timer);timer=null;$('play').textContent='▶ Смотреть'}
function diagram(r){
 const paused=r.gate==='pause',sleeping=r.gate==='sleep'
 const sent=r.winner!==null
 const receiving=sent&&r.gate!=='record'
 $('space').classList.toggle('rest',paused||sleeping)
 $('condition').textContent=paused?'Пауза':'Контекст '+(r.context?'Б':'А')
 let svg='<svg viewBox="0 0 532 273" role="img" aria-label="Шесть входов и три получателя сообщения">'
 for(const [i,s] of r.signals.entries()){
  const x=46+88*i,on=sent&&(r.winner===-1||i===r.winner),local=i===r.local
  const color=on?'#c5ffad':local?'#f8c783':'#78a5a1'
  svg+='<path d="M'+x+' 83 Q'+x+' 118 266 123" fill="none" stroke="'+color+'" stroke-width="'+(on?3:1.2)+'" '+(on?'':'stroke-dasharray="4 5"')+'/>'
  svg+='<rect x="'+(x-37)+'" y="6" width="74" height="77" rx="12" stroke="'+color+'" fill="'+(on?'#205951':'#123b43')+'"/>'
  svg+='<text x="'+x+'" y="26" class="'+(on?'hi':'')+'">'+tag(i)+'</text><text x="'+x+'" y="52" class="sym">'+(paused?'·':icons[s[0]])+'</text><text x="'+x+'" y="73">'+(paused?'—':num(r.scores[i],2))+'</text>'
 }
 const message=sent?(r.winner===-1?'Среднее шести':'Передан сигнал '+tag(r.winner)):paused?'Нет вычислений':'Передача закрыта'
 svg+='<rect x="134" width="264" y="111" height="46" rx="23" stroke="'+(sent?'#bef8a4':'#96aecb')+'" fill="#0b3035"/><text x="266" y="141" class="slot">'+message+'</text>'
 const destinations=[['Текущий план',receiving?'Получил':r.act?'Без сигнала':'Отключён',receiving],['Следующая проба',r.next_focus!=null?'Канал '+tag(r.next_focus):'Без указания',r.next_focus!=null],['Память',r.stored?'Метка '+r.recall:'Нет метки',!!r.stored]]
 destinations.forEach(([a,b,on],j)=>{
  const x=89+177*j,col=on?'#c5ffad':'#729999'
  svg+='<path d="M266 157 C266 181 '+x+' 166 '+x+' 196" stroke="'+col+'" fill="none" stroke-width="'+(on?2.5:1.2)+'" '+(on?'':'stroke-dasharray="4 5"')+'/><rect x="'+(x-84)+'" y="196" width="168" height="70" rx="12" fill="#123d40" stroke="'+col+'"/><text x="'+x+'" y="224">'+a+'</text><text x="'+x+'" y="249" class="'+(on?'hi':'')+'">'+b+'</text>'
 })
 $('network').innerHTML=svg+'</svg>'
 $('channelInfo').textContent=paused?'Внешние события продолжаются. Агент не получает данные и не обновляет состояние.':!sent?'Локально лидирует источник '+tag(r.local)+'. Его прогноз остаётся внутри детектора.':r.winner<0?'Контрольный вариант. Усредняем все шесть прогнозов, отдельного сообщения нет.':'Число под символом — оценка полезности по прошлым прогнозам. Зелёная линия показывает, какой сигнал получил общий доступ.'
}
function work(r){
 diagram(r)
 const paused=r.gate==='pause',hidden=r.gate==='sleep'
 $('phase').textContent='Такт '+r.t+' · '+(r.gate==='open'?(r.t===337&&['sleep','pause'].includes($('strategy').value)?'Пробуждение':['random','mean','blind'].includes($('strategy').value)?modes[$('strategy').value]:'Бодрствование'):modes[r.gate])
 $('decision').textContent=paused?'Состояние заморожено':hidden?'Обучение продолжается':decision(r)
 $('reason').textContent=paused?'До такта 337 нет новых наблюдений, прогнозов или записей. Сохраняется состояние конца такта 240.':hidden?'Локальные детекторы получают сигналы и узнают исход после каждого такта. Ни один пакет не попадает в общий план или архив меток.':r.gate==='record'||r.gate==='closed'?'Планировщик использует старые оценки без сообщения о текущем риске.':'Перед исходом Nous сравнивает риск сбоя для каждого тела и цену резервной копии.'
 $('forecasts').innerHTML=bars(r)
 $('truth').hidden=!$('show').checked
 $('truth').className=r.act&&!r.protected?'wrong':''
 $('truth').textContent='Среда · '+(r.target===null?'Надёжного канала нет.':'Полезный источник '+tag(r.target)+'.')+' Сбой у тела '+tag(r.y)+'. '+(!r.act?'Решение не запрашивалось.':r.protected?'Резерв сработал.':'Сбой не предотвращён.')
 $('counts').textContent='Обновлений · '+r.updates
 $('stored').textContent='Меток · '+r.memories
 $('signals').innerHTML=r.scores?table(['Вход','Символ','Балл','Риск 01','Риск 02','Риск 03'],r.signals.map(([x],i)=>[i===r.winner?'<b>'+tag(i)+'</b>':tag(i),icons[x],num(r.scores[i],4),...r.candidates[i].map(pct)])):'Вычисления остановлены.'
}
function compare(t){
 const s=base.sleep.rows[t-1],p=base.pause.rows[t-1]
 for(const [key,r] of [['asleep',s],['frozen',p]]){
  const n=key==='asleep'?'Сон с обучением':'Полная пауза'
  $(key).innerHTML='<div class="kicker">'+n+'</div><h2>'+decision(r)+'</h2>'+(!r.act?'<p>'+(r.gate==='pause'?'Входы недоступны. После пробуждения будут действовать прежние оценки.':'Общая передача закрыта. В локальном конкурсе лидирует источник '+tag(r.local)+'.')+'</p>':bars(r))+'<p>'+(r.winner===null?'Нет общего сообщения.':'Передан источник '+tag(r.winner)+'. ')+($('show').checked&&r.act?(r.protected?'Резерв сработал.':'Резерв не помог.'):'')+'</p><div class="stats"><span>Обновлений · '+r.updates+'</span><span>Меток · '+r.memories+'</span></div>'
 }
 $('world').textContent='Мир '+base.sleep.seed
 $('raster').innerHTML=['sleep','pause'].map((k,n)=>'<div><span>'+(n?'Пауза':'Сон')+'</span>'+base[k].rows.slice(336,368).map(r=>'<button data-t="'+r.t+'" class="'+(r.protected?'ok':'')+'" aria-pressed="'+(t===r.t)+'" title="Такт '+r.t+'" aria-label="Такт '+r.t+'"></button>').join('')+'</div>').join('')
 const tally=k=>base[k].rows.slice(336,368).reduce((a,r)=>a+r.protected,0)
 $('comparison').textContent='В этом мире после сна защита помогла '+tally('sleep')+' раз из 32. После паузы — '+tally('pause')+'. '+($('show').checked?'На такте '+t+' сбой у тела '+tag(s.y)+'.':'')
}
function memory(t){
 const r=base.trained.rows[t-1]
 $('recall').innerHTML=table(['Условие','Передан','План','Метка позже'],archiveModes.map(k=>{
  const v=base[k].rows[t-1]
  return [modes[k],v.winner===null?'—':tag(v.winner),decision(v),v.stored?'<b>'+v.recall+'</b>':'Нет записи']
 }))
 $('note').textContent='Такт '+t+'. '+($('show').checked?'У сообщения была метка '+r.recall+'. Сбой у тела '+tag(r.y)+'. ':'')+'Сравниваем только доступ к случайной метке. По техническому журналу можно восстановить сам факт действия.'
}

function curve(v){
 const steps=v.windows
 const start=32,top=10,h=93,dx=24
 let out='<svg viewBox="0 0 760 134" role="img" aria-label="Доля верных источников по восемь тактов. На такте 129 начинается повторное обучение."><text x="0" y="18">100%</text><text x="9" y="104">0%</text>'
 out+='<path stroke="#bccbc1" d="M32 10 H752 M32 103 H752" />'
 steps.forEach((v,i)=>{
  const x=start+i*dx,height=Math.max(1,v*h)
  out+='<rect x="'+(x+2)+'" y="'+(top+h-height)+'" width="20" height="'+height+'" rx="2" fill="'+(i>=16&&i<20?'#cc7633':'#15836c')+'"><title>Такты '+(i*8+1)+'–'+(i*8+8)+' · '+pct(v)+'</title></rect>'
 })
 out+='<text x="32" y="121">1</text><text x="416" y="121">129 · смена правила</text><text x="728" y="121">240</text></svg>'
 $('curve').innerHTML=out
 $('learning').textContent='Дополнительный анализ, по восемь тактов на столбец. После смены правила старый канал выбрали '+v.old+' из '+v.n+' агентов. Доля правильных выборов в первом новом окне — '+pct(steps[16])+', в четвёртом — '+pct(steps[19])+'. Медиана начала первой серии из пяти попаданий подряд — '+v.median+'-й такт после смены.'
}

function results(a,b){
 const m=a.means
 $('performance').innerHTML=['trained','random','blind','mean'].map((k,i)=>bar(['Обученный выбор','Случайный вход','Без контекста','Среднее шести'][i],m[k+'_protected'])).join('')
 $('limits').textContent='Надёжный источник выбран в '+pct(m.trained_hit)+' тактов. На чистом шуме ошибка обученного выбора составила '+num(m.trained_null,4)+', случайного — '+num(m.random_null,4)+'. Меньше — лучше.'
 $('morning').innerHTML=['sleep','pause','trained'].map(k=>bar(modes[k],m[k+'_early_protected'])).join('')
 $('same').textContent='Правильная защита за 32 такта. В режиме сна обучение по результатам продолжалось. По качеству прогноза он совпал с бодрствованием. После паузы прежние знания пришлось обновлять.'
 const q=b.means
 $('replay').innerHTML=table(['Что было доступно','Защита','Ошибка Brier'],['pause','replay','scrambled','feedback'].map((k,i)=>[['Ничего','Повтор старых записей','Случайные ответы','Новые сигналы и исходы'][i],pct(q[k+'_protected']),num(q[k+'_error'],5)]))
 $('extra').textContent='После смены правила однократное повторение 96 прежних записей не дало убедительного преимущества перед паузой. Разница ошибок '+num(b.replay_vs_pause[0],5)+' при 95% интервале от '+num(b.replay_vs_pause[1],5)+' до '+num(b.replay_vs_pause[2],5)+'.'
}
function jump(n){
 const input=$('slider');input.value=n
 const t=+input.value
 $('day').textContent='Такт '+t
 $('prev').disabled=t===+input.min
 $('next').disabled=t===+input.max
 const choices=view==='memory'?[[241,'Открытие'],[257,'Смена'],[280,'Сравнить на 280'],[336,'Последняя запись']]:stamps
 $('epochs').innerHTML=choices.map(([d,k],i)=>'<button data-t="'+d+'" aria-pressed="'+(t>=d&&(i+1===choices.length||t<choices[i+1][0]))+'">'+k+'</button>').join('')
 if(view==='work')work(base[$('strategy').value].rows[t-1])
 if(view==='sleep')compare(t)
 if(view==='memory')memory(t)
}
for(const id of ['raster','epochs'])$(id).onclick=e=>{if(e.target.dataset.t){halt();jump(+e.target.dataset.t)}}
$('slider').oninput=e=>{halt();jump(e.target.value)}
$('prev').onclick=()=>{halt();jump(+$('slider').value-1)}
$('next').onclick=()=>{halt();jump(+$('slider').value+1)}
$('show').onchange=()=>jump($('slider').value)
$('play').onclick=()=>{
 if(timer){halt();return}
 const input=$('slider')
 if(input.value===input.max)jump(input.min)
 $('play').textContent='Ⅱ Пауза'
 timer=setInterval(()=>{jump(+input.value+1);if(input.value===input.max)halt()},480)
}
async function read(path,opt){const r=await fetch(path,opt);if(!r.ok)throw Error('HTTP '+r.status);return r.json()}
async function refresh(seed=+$('seed').value,newTab=false){
 if(!Number.isInteger(seed)||seed<0||seed>999999||!$('seed').checkValidity()){$('seed').reportValidity();return}
 halt()
 const nonce=++token
 view=tabs.includes(location.hash.slice(1))?location.hash.slice(1):'work'
 const noise=$('noise').checked,mode=$('strategy').value
 const key=seed+'-'+noise
 if(contextKey!==key){base={};contextKey=key}
 const cache=base
 const required=view==='memory'?archiveModes:view==='sleep'?['sleep','pause']:view==='work'?[mode]:[]
 document.querySelectorAll('nav button').forEach(b=>{
  $(b.dataset.tab).hidden=b.dataset.tab!==view
  b.setAttribute('aria-pressed',String(b.dataset.tab===view))
 })
 $('ready').hidden=$('error').hidden=$('download').hidden=true
 $('loading').hidden=false
 $('modeLabel').hidden=view!=='work'
 $('common').hidden=view==='results'
 $('slider').min=view==='memory'?241:1
 $('slider').max=view==='memory'?336:400
 for(const id of ['seed','random','open'])$(id).disabled=true
 try{
  const [a,b,v]=await(stats??=Promise.all(['experiment','audit','adaptation'].map(s=>read('/results/'+s+'-10.json'))))
  await Promise.all(required.map(async k=>{
   if(!cache[k])cache[k]=await read('/attention-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed,mode:k,null:noise})})
  }))
  if(nonce!==token)return
  $('seed').value=seed
  results(a,b);curve(v)
  jump(newTab?(view==='memory'?280:337):+$('slider').value)
  if(download)URL.revokeObjectURL(download)
  const out=view==='work'?base[mode]:view==='results'?{main:a,extra:b,adaptation:v}:Object.fromEntries(required.map(k=>[k,base[k]]))
  download=URL.createObjectURL(new Blob([JSON.stringify(out)],{type:'application/json'}))
  $('download').href=download
  $('download').download='nous-10-'+key+'-'+(view==='work'?mode:view==='sleep'?'pair':view)+'.json'
  $('ready').hidden=$('download').hidden=false
 }catch(e){if(nonce===token){stats=null;$('error').textContent='Не удалось открыть опыт. Нажмите «Открыть». '+e.message;$('error').hidden=false}}
 finally{if(nonce===token){$('loading').hidden=true;for(const id of ['seed','random','open'])$(id).disabled=false}}
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>location.hash=b.dataset.tab)
window.onhashchange=()=>refresh(undefined,true)
$('open').onclick=()=>refresh()
$('random').onclick=()=>{$('seed').value=Math.floor(Math.random()*1000000);refresh()}
$('seed').onkeydown=e=>{if(e.key==='Enter')$('open').click()}
$('noise').onchange=$('strategy').onchange=()=>refresh()
refresh(42,true)
