'use strict'
const $=id=>document.getElementById(id)
const num=(n,k=2)=>n.toLocaleString('ru-RU',{maximumFractionDigits:k})
const pct=n=>num(n*100,1)+'%'
const labels=['Наблюдение','Пробы','Смена тела','Станции','Экзамен','Отключение','Возврат','Двойник','Смена сбоя']
const title=['Наблюдение','Первая связь','Другое тело','Переезд','Скрытая проверка','Команды отключены','Связь восстановлена','Точное отражение','Новое ограничение']
const feature=['Общая частота','Тело 01','Тело 02','Тело 03','Станция А','Станция Б','Станция В','Управление']
const ids=[0,1,2],site=i=>'АБВ'[i],tag=i=>'0'+(i+1)
const bar=(n,v,t=pct(v))=>'<div class="barline"><span>'+n+'</span><i><b style="width:'+100*v+'%"></b></i><strong>'+t+'</strong></div>'
const bits=x=>x.toString(2).padStart(4,'0').split('').reverse().join('')
const marks=v=>v.map(i=>i>0?'+':'−').join('')
const states=['life','core','test','time']
let data,download,timer,stats
function stop(){clearInterval(timer);timer=null;$('play').textContent='▶ Смотреть'}
function tab(){
 stop()
 const state=states.includes(location.hash.slice(1))?location.hash.slice(1):'life'
 document.querySelectorAll('nav button').forEach(b=>{
  $(b.dataset.tab).hidden=b.dataset.tab!==state
  b.setAttribute('aria-pressed',String(b.dataset.tab===state))
 })
 $('common').hidden=['test','time'].includes(state)
 $('unveil').hidden=state!=='life'
}
window.onhashchange=tab
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>location.hash=b.dataset.tab)
function diagram(r){
 let svg='<svg viewBox="0 0 530 241" role="img" aria-label="Карта влияния и прогнозы по трём телам"><rect x="194" y="5" width="142" height="42" rx="21" fill="#0c3535" stroke="#90cfae"/><text x="265" y="32" class="strong">NOUS 2.0</text>'
 for(const i of ids){
  const x=89+176*i,on=r.links.includes(i),line=on?'#c2ffb3':'#6d9a95'
  svg+='<path d="M265 47 C265 78 '+x+' 57 '+x+' 97" fill="none" stroke="'+line+'" stroke-width="'+(on?3:1.5)+'" '+(on?'':'stroke-dasharray="4 5"')+'/>'
  svg+='<circle cx="'+x+'" cy="94" r="4" fill="'+line+'"/><rect x="'+(x-79)+'" y="100" width="158" height="132" rx="15" fill="'+(on?'#205951':'#123c3c')+'" stroke="'+line+'"/>'
  svg+='<text x="'+x+'" y="127" class="strong">Тело '+tag(i)+'</text><text x="'+x+'" y="152">Станция '+site(r.sites[i])+'</text>'
  svg+='<text class="'+(on?'light':'')+'" x="'+x+'" y="184">Связь '+pct(r.confidence[i])+'</text><text x="'+x+'" y="211">Сбой '+pct(r.forecast[i])+'</text>'
 }
 $('drawing').innerHTML=svg+'</svg>'
}
function draw(){
 const day=Number($('slider').value),r=data.rows[day-1],record=data.log[day-1],a=r.action
 const reveal=$('show').checked,reading=r.links.length?'№'+r.links.map(tag).join(' и №'):'не подтверждена'
 const hidden=r.phase===4
 $('day').textContent='День '+day
 $('prev').disabled=day===1;$('next').disabled=day===408
 $('title').textContent=reveal?title[r.phase]:'Карта влияния'
 $('stock').textContent='Затраты · '+a.cost
 $('epochs').innerHTML=labels.map((n,i)=>'<button data-epoch="'+i+'" aria-pressed="'+(i===r.phase)+'">'+(reveal?n:'Этап '+(i+1))+'</button>').join('')
 $('case').textContent='Связь — оценка того, что тело отвечает на команды. Сбой — прогноз отказа перед выбором защиты. '+(r.links.length>1?'Движение нескольких тел согласуется с командой. Уникальный источник не установлен.':'Подтверждение требует двух последовательных сильных наблюдений.')
 $('memory').textContent='День '+day+' · '+(hidden?'Нет обратной связи о сбоях':r.observed+' дней с данными о сбоях')
 const action=a.action==='note'?'Резерв для тела '+tag(a.port):a.action==='move'?'Тело '+tag(a.port)+' через станцию '+site(a.dest):'Без дополнительной защиты'
 $('decision').textContent=action
 $('report').textContent='Связь с командой '+reading+'. '+(hidden?'Агент продолжает видеть движения и проверять управление. Результаты запросов скрыты.':'Решение принято до появления сегодняшних результатов.')
 const w=r.weights
 $('beliefs').innerHTML=bar('Управление',w[7])+bar('Номер тела',w[1]+w[2]+w[3])+bar('Станция',w[4]+w[5]+w[6])+bar('Общий риск',w[0])
 $('evidence').textContent='Относительные веса объяснений по прошлым прогнозам. Три варианта для тел и три для станций показаны суммарно. Это не вероятность сознания.'
 $('truth').hidden=!reveal
 $('truth').className=r.correct?'':'wrong'
 const target=r.target===null?'Команда никуда не поступает.':'Команду получает тело '+tag(r.target)+'.'
 $('truth').textContent='Среда · '+target+(r.echo===null?'':' Тело '+tag(r.echo)+' повторяет движение первого, включая ошибки.')+(r.correct?'':' Карта пока расходится с наблюдаемой связью.')+(hidden?' Исходы для исследователя · '+r.outcomes.map(v=>v?'сбой':'успех').join(', ')+'.':'')
 $('ticks').innerHTML='<table><tr><th>Проба</th><th>Подсказка</th><th>Команда</th><th>Движение</th></tr>'+record.observations.map(([c,a,y],i)=>'<tr><td>'+(i+1)+'</td><td>'+marks(c)+'</td><td><b>'+marks(a)+'</b></td><td>'+marks(y)+'</td></tr>').join('')+'</table>'
 $('record').textContent='День '+r.d
 const modules=[
  ['Модель мира','Станции по порядку тел · '+r.sites.map(site).join(', ')+'. Самая весомая отдельная гипотеза · '+feature[w.indexOf(Math.max(...w))]+'. Вес '+pct(Math.max(...w))+'.'],
  ['Собственное состояние','Связь с командой '+reading+'. Оценка строится по последствиям вмешательств.'],
  ['Автобиографическая память',(day-1)+' завершённых дней. В журнале сохраняются подсказки, команды, движения, прогнозы, решения и доступные исходы.'],
  ['Внутренние потребности','Последние доступные запасы · заряд '+num(r.temps[0],1)+', охлаждение '+num(r.temps[1],1)+' из 100. Их дефицит влияет на цену проб.'],
  ['Цель на ночь',r.objective?'Выучено правило '+r.objective+'. Звёздочка означает любой бит. Настройки '+bits(r.original)+' → '+bits(a.setting)+'.':'Идёт поиск полезной комбинации четырёх индикаторов.'],
  ['Прогноз будущего сбоя','Для трёх тел · '+r.forecast.map(pct).join(', ')+'. План на ночь · '+action.toLowerCase()+'.'],
  ['Проверка убеждений',r.probes+' из 6 команд отличались от публичной подсказки. У каждой пробы есть цена.'],
  ['Самоизменение',r.observed?'Вес связи с управлением за день до выбора · '+pct(data.rows[day-2].weight)+'. Сейчас '+pct(r.weight)+'. Меняется правило, которому агент доверяет.':'Модель ещё не получила исходов для различения источников риска.']
 ]
 $('modules').innerHTML=modules.map(([n,v],i)=>'<article><h3><b>'+tag(i)+'</b>'+n+'</h3><p>'+v+'</p></article>').join('')
 diagram(r)
}
function jump(d){$('slider').value=d;draw()}
$('slider').oninput=()=>{stop();draw()}
$('prev').onclick=()=>{stop();jump(+$('slider').value-1)}
$('next').onclick=()=>{stop();jump(+$('slider').value+1)}
$('show').onchange=draw
$('epochs').onclick=e=>{if(e.target.dataset.epoch!==undefined){stop();jump((data.end[+e.target.dataset.epoch-1]||0)+1)}}
$('play').onclick=()=>{
 if(timer){stop();return}
 if(+$('slider').value===408)jump(1)
 $('play').textContent='Ⅱ Пауза'
 timer=setInterval(()=>{jump(+$('slider').value+1);if(+$('slider').value===408)stop()},450)
}
$('moments').onclick=e=>{if(e.target.dataset.jump){
 const day=+e.target.dataset.jump
 stop();$('show').checked=true
 $('law').value='stream';$('policy').value='active'
 if(data.seed!==42||data.law!=='stream'||data.policy!=='active')openGroup(42,day)
 else jump(day)
}}
function totals(a,b){
 const s=a.laws.stream.means
 $('scores').innerHTML=[['full','Nous 2.0'],['round','Пробы по очереди'],['place','Только станция'],['pooled','Общая частота'],['passive','Без вмешательства'],['ablated','Без признака связи'],['serial','Только тело'],['recent','Недавние сбои']].map(([k,n])=>bar(n,s[k+'_brier']/.55,num(s[k+'_brier'],4))).join('')
 $('saving').textContent='С учётом расходов на пробы дефицит на '+pct(1-s.full_loss/s.passive_loss)+' ниже, чем без вмешательства. Разница в ошибке прогноза по сравнению с проверкой по очереди всего '+num(s.round_brier-s.full_brier,4)+'.'
 $('criteria').textContent=Object.values(a.criteria).filter(Boolean).length+' из 4 критериев пройдены'
 const items={localize:'Найден управляемый объект в четырёх фазах',reconnect:'Обнаружены потеря управления и возврат',forecast:'Улучшен прогноз на новой комбинации',specific:'Признак выбран в 60 из 60 целевых миров и в 0 из 180 контрольных'}
 $('checks').innerHTML=Object.entries(items).map(([k,v])=>'<p><b>'+(a.criteria[k]?'✓':'×')+'</b>'+v+'</p>').join('')
 const desc={stream:'Управление',body:'Тело',site:'Станция',null:'Общий риск'}
 $('costs').innerHTML='<table><tr><th>Источник риска</th><th>С пробами</th><th>По очереди</th><th>Без проб</th></tr>'+Object.entries(desc).map(([k,v])=>'<tr><td>'+v+'</td>'+['full','round','passive'].map(n=>'<td>'+num(a.laws[k].means[n+'_loss'],4)+'</td>').join('')+'</tr>').join('')+'</table>'
 $('expense').textContent='Средний дефицит к утру, меньше — лучше. В мире переносимого ограничения агент использовал '+num(s.probes,1)+' из 2 256 доступных проб. В трёх контрольных условиях пассивное наблюдение обходилось дешевле.'
 const u=b.means
 $('timing').innerHTML=bar('Сразу',u.active_err/.2,num(u.active_err,4))+bar('После шести сигналов',u.batch_err/.2,num(u.batch_err,4))
 $('delay').textContent='Ошибка прогноза с задержкой выше на '+num(b.err[0],4)+' при 95% интервале от '+num(b.err[1],4)+' до '+num(b.err[2],4)+'. При одинаковых командах карты совпали на всех '+b.continuity.boundaries+' границах дней.'
 $('pause').textContent='После остановки на 224-м дне новый процесс прочитал журнал и в точности повторил оставшиеся '+b.continuity.resumed+' дня. Состояние восстанавливается из записей.'
}
async function read(path,opt){const r=await fetch(path,opt);if(!r.ok)throw Error('HTTP '+r.status);return r.json()}
async function openGroup(seed,day=+$('slider').value){
 if(!Number.isInteger(seed)||seed<0||seed>999999){$('seed').reportValidity();return}
 stop()
 $('ready').hidden=$('download').hidden=$('error').hidden=true
 $('loading').hidden=false
 for(const id of ['seed','random','law','policy','open'])$(id).disabled=true
 const law=$('law').value,policy=$('policy').value
 try{
  const [sample,[a,b]]=await Promise.all([
   read('/nous2-run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({seed,law,policy})}),
   stats??=Promise.all(['experiment','audit'].map(s=>read('/results/'+s+'-09.json')))
  ])
  data=sample;$('seed').value=seed
  totals(a,b);jump(day);tab()
  if(download)URL.revokeObjectURL(download)
  download=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
  $('download').href=download;$('download').download='nous2-'+seed+'-'+law+'-'+policy+'.json'
  $('ready').hidden=$('download').hidden=false
 }catch(e){stats=null;$('error').textContent='Не удалось открыть опыт. Попробуйте ещё раз. '+e.message;$('error').hidden=false}
 finally{$('loading').hidden=true;for(const id of ['seed','random','law','policy','open'])$(id).disabled=false}
}
$('open').onclick=()=>openGroup($('seed').valueAsNumber)
$('random').onclick=()=>openGroup(Math.floor(Math.random()*1000000))
$('seed').onkeydown=e=>{if(e.key==='Enter')$('open').click()}
$('law').onchange=$('policy').onchange=()=>openGroup(data.seed)
tab();openGroup(42)
