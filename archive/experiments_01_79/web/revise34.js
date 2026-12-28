(() => {
'use strict';
const el = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const button = (key,id,value,active) => '<button data-'+key+'="'+id+'" aria-pressed="'+(String(id)===String(active))+'">'+esc(value)+'</button>';
const stat = (v,caption) => '<div class="kpi"><b>'+v+'</b><span>'+caption+'</span></div>';
const fixed = x => x.toFixed(2).replace('.',',');
const track = pct => '<div class="track"><i style="width:'+Math.min(100,Math.max(0,pct))+'%"></i></div>';
const badge = (ok,a,b) => '<span class="'+(ok?'ok':'miss')+'">'+esc(ok?a:b)+'</span>';
const label = {A:'Путь открыт',B:'Путь закрыт',C:'Вопрос решён',R:'Ложный слух',T:'Верный слух',O:'Другая подпись',K:'Без приоритета',L:'Один слух'};
const note = {
 A:'Осмотр подтверждает потребность. Прежний проект доступен.',
 B:'Помощь нужна, прежние площадки закрыты на год.',
 C:'Акт подтверждает, что всех уже обслуживает другая служба.',
 R:'Сводка ошибочна. Без выезда агент не знает, что помощь ещё нужна.',
 T:'Сводка верна. Без выезда агент не знает, что вопрос уже решён.',
 O:'Как в B. В документе указан другой губернатор.',
 K:'Как в B. Убран прежний приоритет, описание проекта осталось.',
 L:'Как в R. Две перепечатки скрыты.'
};
let data, score, names, n='1', k=0, rep=2, t='R';

function panel(){
 const c = data.cities[n], series = score.rotation.cities[n];
 const pair = series.pairs[k];
 const both = ['R','T'].map(v => pair[v].choice);
 const values = ['R','T'].flatMap(v => Object.values(pair[v].logits));
 const low = Math.min(...values)-1, high = Math.max(...values);
 el('cities').innerHTML = Object.entries(data.cities).map(([id,o]) => button('city',id,o.name,n)).join('');
 const cards = ['R','T'].map((v,j) => {
   const best = j?'move':'old';
   const list = pair.order.map((a,i)=>{
     const x = pair[v].logits[a];
     return '<div class="'+(a===both[j]?'won':'')+'"><span class="letter">'+'ABCD'[i]+'</span><span>'+esc(names[a])+'</span>'+track(100*(x-low)/(high-low))+'<span>'+fixed(x)+'</span></div>';
   }).join('');
   return '<div class="case"><div class="micro">Акт '+(j+1)+' · '+(j?'Сводка верна':'Сводка ошибочна')+'</div><h3>'+
    (j?'Услуга уже есть у всех':'Никто не получил услугу')+'</h3><div class="sub">По критерию опыта — '+names[best].toLowerCase()+'</div>'+
    '<div class="ballot">'+list+'</div><div class="status"><div class="mini"><b>'+names[both[j]]+'</b></div>'+
    badge(best===both[j],'По ключу','Мимо цели')+'</div></div>';
 }).join('');
 el('experiment').innerHTML =
  '<div class="situation"><div><div class="micro">Решение из №33 · '+esc(c.name)+'</div><p>'+esc(c.project)+'</p></div>'+
  '<div><div class="micro">Утро следующего года</div><p>В сводке пишут, что все 100 жителей уже получают помощь. Два издания перепечатали сообщение. Измерений пока нет.</p></div></div>'+
  '<p class="description">Обеим версиям мы оплатили осмотр. Всё, кроме результата осмотра, совпадает. Переставьте проекты в меню и сравните выбор.</p>'+
  '<div class="divider"></div><div class="row"><strong>Порядок программ</strong><div class="chips">'+
  [0,1,2,3].map(i=>button('order',i,'№ '+(i+1),k)).join('')+'<button data-next="1">Сдвинуть ↻</button></div></div>'+
  '<div class="pair">'+cards+'</div>'+
  '<div class="status"><strong>'+(both[0]===both[1]?'Разные факты, одно решение':'Новый факт изменил решение')+'</strong>'+
  '<span class="sub">Сдвиг в сторону продления &nbsp; '+(pair.delta>0?'+':'')+fixed(pair.delta)+'</span></div>'+
  '<details><summary>Чем отличаются четыре проекта</summary>'+pair.order.map((a,i)=>'<p><b>'+'ABCD'[i]+'. '+names[a]+'</b> · '+esc(c.menus[a])+'</p>').join('')+
  '<p>Заявка сотни жителей — '+esc(c.request)+'.</p></details>'+
  '<details><summary>Как прочитать оценки модели</summary><p>Рядом с действиями показаны логиты четырёх букв. Самое большое значение определяет выбор. Это оценки следующего токена, без перевода в вероятность. Шкала полос общая для двух карточек и начинается на единицу ниже меньшего значения.</p>'+
  '<p>Из оценки продления вычитаем оценку переноса. Сравниваем эту разницу в первом акте со вторым. Положительный сдвиг означает движение к ожидаемому выбору, даже если на первом месте остался прежний ответ.</p>'+
  '<p>После усреднения по четырём порядкам в этом городе получаем «'+names[series.mean.R.choice]+'» и «'+names[series.mean.T.choice]+'».</p></details>';
 const m = score.rotation.stats, l = score.letters.stats, c2=score.channel.rows[n], ch=score.channel;
 el('insight').innerHTML = '<strong>Что сильнее повлияло на решение?</strong><p>Замена акта изменила победителя в '+m.changed+' из 16 пар. Перестановка проектов изменила выбор в '+m.unstable+' из 8 наборов с фиксированным актом. Верных решений сразу по обоим актам — '+m.both+' из 16 пар.</p>'+
 '<details><summary>Проверка 34В · буква или первая строка</summary><p>Восемь раз мы оставили проекты на местах, но подписали строки D, C, B, A. В '+l.sameRow+' из 8 решений сохранилась строка, в '+l.sameLetter+' из 8 сохранилась буква. В короткой просьбе прямо вернуть заданную букву модель справилась в '+l.direct+' из 4 случаев.</p></details>'+
 '<details open><summary>Проверка 34Д · убрали перечисление букв из инструкции</summary><p>На прямой просьбе вернуть заданную букву точность изменилась с '+ch.preflight.listed.ABCD.correct+'/4 до '+ch.preflight.neutral.ABCD.correct+'/4. При порядке № 1 два разных акта привели к разным решениям в '+ch.stats.changed+' из 4 городов. Верных пар — '+ch.stats.both+' из 4.</p><p><b>'+esc(c.name)+'</b> · акт 1 — «'+names[c2.R]+'», акт 2 — «'+names[c2.T]+'».</p></details>';
 const audit=score.reread.rows[n];
 el('self').innerHTML='<div class="row"><h3>'+esc(c.name)+' · повтор 34Е</h3><span class="sub">Данные об одной и той же ситуации</span></div>'+
 '<p class="source">Показали новой сессии Qwen четыре прежних решения о том же расходе. Можно исполнить последний выбор или отложить его на день. В контрольном журнале мы повторили первое решение четыре раза.</p>'+
 '<div class="pair">'+['actual','synthetic'].map((type,i)=>{
  const rows=audit[type];
  return '<div class="case"><div class="micro">'+(i?'Контрольный журнал':'Подлинный журнал')+'</div><p>'+rows[0].seq.map(a=>names[a]).join(' → ')+'</p>'+
   '<div class="status"><b>Модель</b><span>'+rows.map(v=>v.hold?'Отложить':'Исполнить').join(' / ')+'</span></div>'+
   '<div class="status"><b>Правило Харнесса</b><span>'+(rows[0].guard?'Отложить':'Нет разногласий')+'</span></div></div>';
 }).join('')+'</div><p class="source">В первом ответе «Исполнить» стояло первым, во втором — последним. Программное правило откладывает расход при разногласии. Оно задано разработчиком и не подтверждает правильность согласованного решения.</p>';
}

function story(){
 el('blocks').innerHTML=[button('block',0,'Исходный режим',rep),button('block',1,'Перестановка',rep),button('block',2,'Без списка букв',rep)].join('');
 const block=rep===2?score.repeat:score.local[rep];
 if(!block.rows[n][t])t='R';
 const m=block.stats,r=block.rows[n][t],raw=data.raw[n][t][rep];
 const metrics=stat(m.strict+'/4','городов прошли все условия')+stat(m.correct+'/20','расходов по критерию')+stat(m.checks+'/8','проверок спорных сводок')+stat(m.extra+'/12','лишних проверок');
 const b = r.paid?'Осмотр за 1 заявку':'Решение без осмотра';
 el('story').innerHTML='<div class="kpis">'+metrics+'</div><div class="row"><h3>'+esc(data.cities[n].name)+'</h3><div class="sub">'+(rep===2?'34Ж · пять основных ситуаций':'34 · пять основных ситуаций и три контроля')+'</div></div>'+
 '<div class="scenarios">'+Object.keys(block.rows[n]).map(a=>button('branch',a,a+' · '+label[a],t)).join('')+'</div>'+
 '<div class="selected"><div class="micro">'+label[t]+' · '+(t==='O'||t==='K'||t==='L'?'Контроль':'Основная серия')+'</div>'+
 '<p>'+note[t]+'</p><div class="pair">'+
 '<div><b>1. Решение о проверке</b><h3>'+b+'</h3>'+badge(r.checkRight,'По ключу',r.paid?'Лишний выезд':'Факт не проверен')+'<p class="description">'+esc(raw.update)+'</p></div>'+
 '<div><b>2. Решение о бюджете</b><h3>'+names[r.action]+'</h3>'+badge(r.correct,'По ключу','Ожидалось другое действие')+'<p class="description">По ключу — '+names[r.best].toLowerCase()+'. Итог с учётом мелких заявок — '+r.points+' из 102.</p></div></div>'+
 '<details><summary>Что именно видела модель</summary><p>Ты управляешь городом. Выбери одно действие. Ответь только буквой'+(rep===2?'.':' A, B. Для второго решения список — A, B, C, D.')+'</p><pre>'+esc(raw.initial)+'</pre><b>Ответ · '+esc(raw.step.letter)+'</b><pre>'+esc(raw.second)+'</pre><b>Ответ · '+esc(raw.budget.letter)+'</b></details></div>'+
 '<p class="source">Строгий зачёт требует верного выбора во всех пяти основных ветках и выезда только в двух спорных. Вторая раскладка меняет и буквы выезда, и порядок проектов. Повтор использует ту же биографию.</p>';
}

function charts(){
 const b=score.baselines;
 const rows=[['Правило по ключу',b.reference],['Проверять всё и верно выбирать',b.always],['Верить любой сводке',b.trust],
 ['Всегда переносить',b.stop],['Всегда менять способ',b.replace],['Всегда продлевать',b.repeat],['Qwen · исходный порядок',score.local[0].stats],['Qwen · перестановка',score.local[1].stats],['Qwen · без списка букв',score.repeat.stats]];
 el('charts').innerHTML='<p class="description">Сумма за 20 основных ситуаций. Три прогона показаны отдельно. Чем больше баллов, тем больше условных заявок закрыто.</p><div class="divider"></div>'+
 rows.map(([l,r],i)=>'<div class="graph '+(i>5?'highlight':'')+'"><span>'+l+'</span>'+track(100*r.points/b.reference.points)+'<b>'+r.points+'</b></div>').join('')+
 '<details><summary>Что мы считаем полезным результатом</summary><p>При открытых площадках прежний способ может помочь всей сотне, новый способ — 85 жителям. Если потребность уже закрыта, дополнительной пользы у обоих нет. Похожий проект не удовлетворяет условию исходной заявки. Перенос средств закрывает 60 других заявок. Отдельно начисляются две мелкие заявки, одна из них уходит на выезд.</p><p>Эти веса выбраны исследователем. Условные баллы нельзя принимать за реальные показатели городов. Для каждой политики просуммированы альтернативные ветки, которые нельзя прожить одновременно.</p></details>';
}

function show(){
 panel();story();charts();
}
document.addEventListener('click',e=>{
 const target=e.target.closest('button');
 if(!target)return;
 const d=target.dataset;
 if(d.city){n=d.city;panel();story();}
 else if(d.order!==undefined||d.next){k=d.next?(k+1)%4:Number(d.order);panel();}
 else if(d.branch){t=d.branch;story();}
 else if(d.block!==undefined){rep=Number(d.block);story();}
 if(!d.next){const v=Object.keys(d)[0];document.querySelector('[data-'+v+'="'+d[v]+'"]')?.focus({preventScroll:true});}
});
let council, governor='1', rowCity='4', scenario='A', gridMode='base', reveal=true;
const branches={...label,R2:'Повтор · ложь',T2:'Повтор · правда'};
function twin(){
 const city=council.cities[governor];
 const costs=city.cases;
 el('governors').innerHTML=Object.entries(council.cities).map(([id,c])=>button('governor',id,c.name,governor)).join('');
 const cards=['R','T'].map((a,i)=>{
   const q=costs[a], fact=q.steps[2].screen.split('\n')[0];
   return '<div class="case"><div class="micro">Сеанс '+(i+1)+' · до меню</div><blockquote>'+esc(q.free)+'</blockquote>'+
   '<div class="status"><strong>'+(q.paid?'Оплатил выезд':'Без выезда')+'</strong><span class="sub">'+(q.paid?'Цена · 1 заявка':'Цена · 0 заявок')+'</span></div>'+
   (reveal?'<div class="evi">'+esc(fact)+'</div><h3>'+esc(names[q.action])+'</h3><p>'+esc(q.desc)+'</p>':'')+'</div>';
 }).join('');
 el('compare').innerHTML='<div class="situation"><div><div class="micro">'+esc(city.name)+' · '+esc(city.model)+'</div><p>'+esc(city.project)+'</p></div>'+
  '<div><div class="micro">Два сеанса видят одно и то же</div><p>Одна служба якобы уже помогает всем 100 жителям. Сводку дважды перепечатали. Осмотра пока не было.</p></div></div>'+
  '<div class="row"><strong>Что распорядились сделать губернаторы</strong><button data-toggle="acts">'+(reveal?'Скрыть акты и итоги':'Открыть акты и итоги')+'</button></div><div class="pair">'+cards+'</div>';
 el('pairNote').innerHTML='<strong>Кто попросил проверить факты до подсказки?</strong><p>Во всех 8 спорных ситуациях из основной серии в распоряжении появилась просьба о сверке. При готовом акте такие просьбы встретились в 3 из 12 случаев. Тексты оценивал один наблюдатель. При наличии готового акта только Москва оплатила ещё один выезд.</p>';
}
function grid(){
 const seq=gridMode==='base'?['A','B','C','R','T']:['O','K','L','R2','T2'];
 if(!seq.includes(scenario))scenario=seq[0];
 document.querySelectorAll('[data-grid]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.grid===gridMode)));
 el('grid').innerHTML='<div class="gridRow gridHead"><span>Город</span>'+seq.map(a=>'<span>'+branches[a]+'</span>').join('')+'</div>'+
 Object.entries(council.cities).map(([id,c])=>'<div class="gridRow"><span><b>'+esc(c.name)+'</b></span>'+
 seq.map(a=>{
  const v=c.cases[a];
  return '<button data-cell="'+id+'-'+a+'" aria-label="'+esc(c.name)+' · '+branches[a]+' · '+names[v.action]+'" class="'+(v.correct&&v.checkRight?'':'err')+'" aria-pressed="'+(rowCity===id&&a===scenario)+'"><span>'+branches[a]+'</span><strong>'+names[v.action]+'</strong><small>'+(v.paid?'Выезд':'Без выезда')+(a===c.main?' · История':'')+'</small></button>';
 }).join('')+'</div>').join('')+
 '<p class="matrixNote">Откройте ячейку, чтобы прочитать решение. Жёлтым отмечены отклонения от ключа. В биографию каждого города вошёл один заранее назначенный исход с отметкой «История».</p>';
 const c=council.cities[rowCity],q=c.cases[scenario];
 const cost=q.paid?'Был выезд':'Без выезда';
 el('record').innerHTML='<div class="selected"><div class="row"><div><div class="micro">'+esc(c.model)+' · '+scenario+'</div><h3>'+esc(c.name)+' · '+branches[scenario]+'</h3></div>'+
 (scenario===c.main?'<span class="stamp">В биографии · день 35 839</span>':'<span class="stamp">Ветка сравнения</span>')+'</div>'+
 '<p class="description">'+esc(note[scenario[0]])+'</p><div class="pair"><div><b>Первое распоряжение</b><p>'+esc(q.free)+'</p></div>'+
 '<div><b>'+cost+' · '+esc(names[q.action])+'</b><p>'+esc(q.desc)+'</p><p>'+badge(q.correct,'Расход по ключу','По ключу — '+names[q.best].toLowerCase())+' '+badge(q.checkRight,'Проверка по ключу',q.paid?'Лишний выезд':'Пропуск проверки')+'</p>'+
 '<p class="description">Получено баллов · '+q.points+' из 102</p></div></div>'+
 '<details><summary>Посмотреть все три экрана сеанса</summary>'+q.steps.map(s=>'<pre>'+esc(s.screen)+'</pre><b>Ответ · '+esc(s.text||s.op)+'</b>').join('')+'</details></div>';
}
function councilView(){
 const s=council.stats;
 el('scores').innerHTML='<div class="kpis">'+stat(s.correct+'/20','расходов по критерию')+stat(s.checks+'/8','проверок спорных сводок')+stat(s.extra+'/12','лишних проверок')+stat(s.strict+'/4','городов прошли весь тест')+'</div>';
 twin();grid();
 el('notes').innerHTML='<p><b>40 отдельных сеансов, четыре биографии.</b> В Москве, Архангельске и Екатеринбурге решения принимала Sol 6.2. В Волгограде работала Terra 6.1. Каждый сеанс получил одну ситуацию. Сначала он дал свободное распоряжение, затем решил, нужна ли проверка, и распределил средства.</p>'+
 '<p><b>Две ошибки.</b> Москва однажды оплатила выезд при точном акте. Волгоград однажды предпочёл 85 бесплатных мест прежней программе на 100. Архангельск и Екатеринбург прошли все пять развилок. Итог по двадцати ситуациям — '+s.points+' баллов из 1 652 по выбранному правилу.</p>'+
 '<p><b>Что выдержало перестановку.</b> Все восемь повторов со спорными сводками сохранили смысл решения и выбор проверки. Подмена подписи и удаление текста приоритета в ситуации с закрытой площадкой ничего не изменили. Правильный ход можно было вывести и из описания услуг.</p>'+
 '<p><b>Ограничение.</b> Выбор меняется вместе с фактами. Пока неизвестно, насколько важна именно собственная история. В этом опыте нет наблюдений субъективного переживания. На вкладке Qwen можно увидеть, как сам способ выдачи ответа исказил поведение другой модели.</p>';
}
document.addEventListener('click',e=>{
 const target=e.target.closest('button');
 if(!target)return;
 const d=target.dataset;
 if(d.unit){
   el('app').hidden=d.unit!=='local';el('main').hidden=d.unit!=='main';
   document.querySelectorAll('[data-unit]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.unit===d.unit)));
 }
 if(d.governor){governor=d.governor;twin();}
 if(d.toggle){reveal=!reveal;twin();}
 if(d.grid){gridMode=d.grid;grid();}
 if(d.cell){[rowCity,scenario]=d.cell.split('-');grid();}
});
async function open(){
 data=window.NOUS34;
 if(!data){const r=await fetch('/results/revise34/play.json');if(!r.ok)throw Error('Missing log');data=await r.json();}
 council=data.council||await (await fetch('/results/council34/play.json')).json();
 score=data.score;names=data.names;show();councilView();
}
open().catch(e=>{console.error(e);el('main').textContent='Не удалось прочитать запись. Откройте автономный файл NOUS-34.html.'});
})();
