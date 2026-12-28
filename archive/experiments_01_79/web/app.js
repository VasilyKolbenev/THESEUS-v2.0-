"use strict";
const $=id=>document.getElementById(id);
const show=(id,text)=>{$(id).textContent=text};
const pct=x=>(x*100).toLocaleString('ru-RU',{maximumFractionDigits:1})+'%';
const arrow=d=>d===1?'→':'←';
const modes={direct:'Прямое',mirror:'Зеркальное',auto:'Автоматика'};
const labels=['Команда действует прямо','Команда действует зеркально','Точка следует цели сама'];
let state=null,busy=false;
function node(tag,text,cls){
  const n=document.createElement(tag);if(cls)n.className=cls;
  if(text!==undefined)n.textContent=text;return n;
}
function stat(label,value){
  const el=node('div');el.append(node('small',label),node('strong',value));return el;
}
function bar(label,value,width){
  const box=node('div',undefined,'belief'),line=node('div',undefined,'spread');
  const track=node('div',undefined,'track'),fill=node('i');
  line.append(node('span',label),node('b',value));fill.style.width=width*100+'%';
  track.append(fill);box.append(line,track);return box;
}
function report(s){
  if(!s.mind.steps)return 'У агента пока нет наблюдений. Все три объяснения равновероятны.';
  const words={
    direct:'Команды, вероятно, действуют прямо. Для движения вправо стоит дать команду вправо.',
    mirror:'Похоже, управление зеркальное. Для движения вправо стоит дать команду влево.',
    auto:'Точка, вероятно, движется к цели сама. Совпадение с командой ещё не доказывает управление.',
    unknown:'Данных пока недостаточно. Агент проверит, какая команда лучше различает возможные объяснения.'
  };
  return words[s.model.likely];
}
function paint(s){
  state=s;
  const m=s.mind,d=s.next,x=s.model;
  show('status','Агент запущен');
  $('identity').replaceChildren(...s.roster.map(([id],i)=>new Option('№ '+(s.roster.length-i)+' · '+id.slice(0,7),id)));
  $('identity').value=m.identity;
  $('mode').value=s.world;
  show('step','Шаг '+(m.steps+1));
  show('phase',d.probing?'Проверка гипотезы':'К цели');
  show('target','Цель '+arrow(d.cue));show('command','Команда '+arrow(d.command));
  $('goal').setAttribute('cx',d.cue===1?424:56);
  $('path').setAttribute('d',d.right>.5?'M240 82 Q320 6 424 82':'M240 82 Q160 6 56 82');
  $('left').setAttribute('r',5+10*(1-d.right));$('right').setAttribute('r',5+10*d.right);
  show('pr',pct(d.right));show('pl',pct(1-d.right));
  $('stage').setAttribute('aria-label','Прогноз движения влево '+pct(1-d.right)+', вправо '+pct(d.right));
  show('last',m.last?'Шаг '+m.steps+'  ·  цель '+arrow(m.last[0])+'   команда '+arrow(m.last[1])+'   результат '+arrow(m.last[2]):'Наблюдений пока нет. Прогноз рассчитан до первого хода.');
  show('summary',report(s));
  $('beliefs').replaceChildren(...m.beliefs.map((p,i)=>bar(labels[i],pct(p),p)));
  show('ifL',pct(x.right_if_left));show('ifR',pct(x.right_if_right));
  const odds=plan=>pct(plan.cue===1?plan.right:1-plan.right);
  show('blank','Следующий ход с опытом '+arrow(d.command)+' · шанс попасть '+odds(d)+'. С нулевым опытом на этом шаге '+arrow(s.blank.command)+' · '+odds(s.blank)+'.');
  show('log-count',m.steps);
  const r=s.restart;
  $('memory').replaceChildren(node('span','Процесс '+s.pid),node('span','Сохранено шагов · '+m.steps));
  if(r&&r.identity===m.identity){
    const ok=r.same_state&&r.same_decision&&r.different_process;
    $('memory').append(node('b',ok?'Шаг '+r.step+' · память и решение совпали':'Проверка не пройдена'));
    show('hint','Процесс '+r.old_pid+' завершён. Процесс '+r.pid+' прочитал состояние с диска. Сравнение выполнено до следующего хода.');
  }else if(s.restored){
    show('hint','При запуске из памяти восстановлен шаг '+s.restored+'. Для сравнения до и после нажмите «Перезапустить процесс».');
  }else{
    show('hint','Дайте агенту 24 хода, затем перезапустите процесс. Проверим состояние и решение на следующем шаге. Входные данные берутся из SQLite на этом компьютере.');
  }
  $('entries').replaceChildren();
  if(!s.events.length)$('entries').append(node('p','Сделайте первый ход на вкладке лаборатории.'));
  for(const e of [...s.events].reverse()){
    const line=node('div',undefined,'logline');
    const before=e.decision,expected=before.right>=.5?1:-1;
    const index=e.after.beliefs.indexOf(Math.max(...e.after.beliefs));
    line.append(stat('Шаг',e.n),stat('Цель',arrow(before.cue)),stat(before.probing?'Проба':'Команда',arrow(before.command)),
      stat('Прогноз',arrow(expected)+' '+pct(Math.max(before.right,1-before.right))),stat('Итог',arrow(e.actual)),
      stat('Лидер после хода',Object.values(modes)[index]+' '+pct(e.after.beliefs[index])));
    $('entries').append(line);
  }
}
function tests(t){
  const out=$('results');out.replaceChildren();
  if(!t.episodes){out.append(node('p','Запустите python -B -m nous.experiment для новой серии.'));return}
  const cards=node('div',undefined,'bench');
  cards.append(stat('Совпали все '+t.holdout+' следующих шагов',t.continuations+' / '+t.episodes),
    stat('Верно определён механизм',t.correct+' / '+t.episodes),
    stat('Стирание оценки изменило ход',t.changed+' / '+t.episodes));
  out.append(cards,node('h3','Ошибка прогноза · чем меньше, тем лучше'));
  for(const [k,l] of [['restored','Своя память'],['blank','Равные шансы'],['swapped','Чужая самооценка']]){
    out.append(bar(l,t.brier[k].toFixed(3).replace('.',','),t.brier[k]));
  }
  out.append(node('p','После скрытой смены механизма в '+t.adapted+' опытах из '+t.episodes+' агент хотя бы раз верно определил новый режим с уверенностью от 80% за следующие '+t.adapt_limit+' хода. Это первая верная оценка, её устойчивость здесь не измерялась.'),
    node('p','Отдельный прогон · '+new Date(t.timestamp).toLocaleString('ru-RU')+' · процессы '+t.writer_pid+' и '+t.reader_pid,'tiny'));
}
async function request(path,data){
  const opts=data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{};
  const r=await fetch(path,{cache:'no-store',...opts});
  const obj=await r.json();if(!r.ok)throw Error(obj.error||'Ошибка сервера');
  return obj;
}
async function act(action,extra={}){
  if(busy)return;
  busy=true;$('error').hidden=true;
  const controls=[...document.querySelectorAll('button:not([data-tab]),select')];
  controls.forEach(e=>e.disabled=true);
  try{
    if(action==='restart')show('status','Перезапуск…');
    const s=action==='read'?await request('/state'):await request('/act',{action,...extra,revision:state.revision,boot:state.boot});
    if(s.stopped){
      show('status','Остановлен');show('error','Память на диске. Для продолжения откройте Start-Nous.cmd в ProjectNous.');
      $('error').hidden=false;return;
    }
    paint(s);controls.forEach(e=>e.disabled=false);
  }catch(error){
    show('error',error.message+' Проверьте соединение и обновите страницу перед продолжением.');
    $('error').hidden=false;show('status','Пауза');
  }finally{busy=false}
}
for(const btn of document.querySelectorAll('[data-tab]'))btn.onclick=()=>{
  for(const b of document.querySelectorAll('[data-tab]')){
    const yes=b===btn;b.setAttribute('aria-pressed',String(yes));$(b.dataset.tab).hidden=!yes;
  }
};
for(const [id,count] of [['one',1],['eight',8],['many',24]])$(id).onclick=()=>act('step',{count});
$('reboot').onclick=()=>act('restart');
$('mode').onchange=e=>act('mode',{mode:e.target.value});
$('identity').onchange=e=>act('select',{identity:e.target.value});
$('new').onclick=()=>act('new');
$('stop').onclick=()=>act('stop');
act('read');
request('/experiment').then(tests).catch(()=>tests({}));
