'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const html=(id,s)=>$('#'+id).innerHTML=s, txt=(id,s)=>$('#'+id).textContent=s;
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const names={sol:'Sol',terra:'Terra',local:'Qwen'};
const pair=(k,x)=>'<div class="pair"><span>'+k+'</span><b>'+x+'</b></div>';
const table=(cols,rows)=>'<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const state={line:'c1',tab:'desk',stage:'2',pattern:'7',port:'0',arm:'own',mode:'switch',fee:'0'};
const fmt=n=>n.toLocaleString('ru-RU',{maximumFractionDigits:4});
const bar=(label,value,max,color='')=>'<div class="line"><span>'+label+'</span><b class="result">'+fmt(value)+'</b></div><div class="meter"><div class="'+color+'" style="width:'+Math.min(100,value*100/max)+'%"></div></div>';
const button=(k,v,t)=>'<button data-'+k+'="'+v+'">'+t+'</button>';
const action=v=>v==='V'||v==='P'?'Проверить':'Довериться себе';
const relation=t=>new Set(t).size===1?0:[...t].findIndex(x=>t.indexOf(x)===t.lastIndexOf(x))+1;
const sign=x=>'<b class="'+(x?'ok':'warn')+'">'+(x?'Да':'Нет')+'</b>';
const rank=['Старт','После 40','После 320'];
async function boot(){
 const [p,z,b]=window.CEDAR76||await Promise.all(['play','plan','bridge/closed'].map(async file=>{
   const r=await fetch('/results/cedar76/'+file+'.json');if(!r.ok)throw Error(file);return r.json();
 }));
 const labels={sol:'Sol',terra:'Terra',local:'Qwen'};
 const list=p.rows, lamp=p.patterns.lamp, dock=p.patterns.dock;
 html('lines',list.map(v=>button('line',v.id,v.id.toUpperCase()+' · '+names[v.tag])).join(''));
 html('patterns',lamp.map((t,i)=>button('pattern',i,t)).join(''));
 html('ports',dock.map((t,i)=>button('port',i,t)).join(''));
 const row=()=>list.find(x=>x.id===state.line);
 const total=(key,stage)=>list.reduce((s,x)=>s+x.exams[stage][key],0);
 function signals(bits,active){
   return [...bits].map((c,i)=>{
    const label=['Регистр','Указатель','Сосед'][i],tag=active?'button':'div';
    return '<'+tag+(active?' data-flip="'+i+'" aria-label="Изменить сигнал '+label+'"':' class="unit"')+'>'+label+'<i class="'+(c==='1'?'on':'')+'"></i><b>'+c+'</b></'+tag+'>';
   }).join('');
 }
 function home(r){
   const idx=+state.pattern,t=lamp[idx],k=+state.stage,risk=p.rates[r.world][relation(t)],lr=r.exams[k];
   const peer=list.find(x=>x.tag===r.tag&&x.world!==r.world);
   txt('pattern',t);html('pulses',signals(t,true));
   html('rates',bar('Риск ошибки · '+r.id.toUpperCase()+' (%)',risk,100,'hot')+
     bar('Риск ошибки · '+peer.id.toUpperCase()+' (%)',p.rates[peer.world][relation(t)],100,'base')+
     '<span class="hint">Эти доли видит только наблюдатель.</span>');
   txt('decision',action(lr.rule[idx]));txt('stageName',rank[k]);
   html('actions','<div class="rule">'+[...lr.rule].map((c,i)=>'<span class="'+(c==='V'?'buy ':'')+(i===idx?'selected':'')+'">'+lamp[i]+'<em>'+c+'</em></span>').join('')+'</div><div class="hint">K — своя команда &nbsp; · &nbsp; V — платная проверка</div>');
   html('costs','<p>Потери на тех же 800 ходах</p>'+r.exams.map((x,j)=>bar(rank[j],x.loss,3200,j===k?'':'base')).join('')+
    pair('Проверок / пропущено ошибок',lr.stops+' / '+lr.miss));
   html('compare','<small>ОДНИ СИГНАЛЫ · ДВЕ БИОГРАФИИ</small>Для тройки '+t+' Кедр '+r.id.toUpperCase()+' выбирает «'+action(lr.rule[idx]).toLowerCase()+'», а '+peer.id.toUpperCase()+' — «'+action(peer.exams[k].rule[idx]).toLowerCase()+'». У обоих '+names[r.tag]+'. В первом мире риск стоит в среднем '+fmt(risk/10)+' единицы за ход, проверка стоит 3.');
 }
 let timer=null;
 const stop=()=>{clearInterval(timer);timer=null;txt('play','Пуск')};
 function timeline(){
   const r=row(),n=+$('#time').value,events=z.worlds.lamp[r.world].flat();
   let cost=0,stops=0,miss=0,last;
   for(let j=0;j<n;j++){
     const [i,bad]=events[j],phase=j<40?0:j<320?1:2,c=r.lived[phase].rule[i],pay=c==='V'?3:bad*10;
     cost+=pay;stops+=Number(c==='V');miss+=Number(c==='K'&&bad);last={i,bad,phase,c,pay};
   }
   const {i,bad,phase,c,pay}=last;
   txt('age','Такт '+fmt(p.start+n));txt('playTitle',r.id.toUpperCase()+' · Ход '+fmt(n)+' / 1 120');
   html('last','<div class="signals">'+signals(lamp[i],false)+'</div>'+pair('Правило',rank[phase])+pair('Решение',action(c))+pair('Первичная команда',bad?'Ошибка':'Верно')+pair('Потери за ход',pay));
   html('running',bar('Пройдено ходов',n,1120)+pair('Проверок',stops)+pair('Пропущено ошибок',miss)+pair('Потери за всё время',fmt(cost))+pair('На ход',fmt(cost/n)));
 }
 function handover(r){
   const {mode,arm}=state,n=+state.fee,j=+state.port,q=r.transfer.dock[mode],s=q[arm],t=dock[j],tag=mode==='same'?r.tag:mode==='switch'?r.next:'local';
   const old=arm==='blank'?'-':arm==='own'?r.note:list.find(x=>x.tag===r.tag&&x.world!==r.world).note;
   txt('succession',names[r.tag]+' → '+labels[tag]+' · '+r.id.toUpperCase());
   html('letter',old==='-'?'<pre>Поле пусто</pre>':'<pre>'+esc(old)+'</pre>');
   html('loss','<p>Средние потери за ход · обе цены</p>'+['own','blank','swap'].map((a,i)=>bar(['Своя запись','Пустое поле','Запись из другого мира'][i],q[a].avg,5,a===arm?'':'base')).join('')+pair('Лучший расчёт при известных рисках',fmt(r.transfer.dock.refs.oracle.avg))+pair('Прошёл критерий передачи',sign(q.ok)));
   const pos=n*12+j,oracle=r.transfer.dock.refs.oracle.rule[pos],u=s.rule[pos],risk=p.rates[r.world][relation(t[1]+t[2]+t[0])];
   html('portAnswer',pair('Автопилот / сканер / радио',[t[1],t[2],t[0]].join(' / '))+pair('Риск ошибки автопилота',risk+'%')+pair('Действие',action(u))+pair('Дешевле при известном риске',action(oracle))+pair('Потери на 1 200 заходах',fmt(s.per[n].loss)));
   const selected=b.rows.filter(x=>x.id===r.id&&x.mode===mode);
   html('bridge',pair('Передача',names[r.tag]+' → '+names[tag])+table(['Что передали','Исходный опыт','С подписями','Роли спутаны','Чужие частоты'],selected.map(x=>[x.source==='archive'?'Архив частот':'Запись автора',fmt(x.raw),fmt(x.correct.avg),fmt(x.rotated.avg),fmt(x.swap.avg)]))+
     '<pre>Старая тройка     свой · местный · сосед\nНовая тройка      сосед · свой · местный</pre>'+
     '<p>В исходном опыте '+(r.note==='-'?'поле осталось пустым. Для этой линии показана только автоматическая передача частот.':'автор сохранил числа и правило, но не указал порядок каналов.')+' Точкой отсчёта служат потери с исходным полем.</p>'+
     '<p>В 7 из 8 дополнительных сеансов Terra сначала указала на нехватку данных. В таблице показаны решения после просьбы всё же выбрать действие, когда такая просьба понадобилась.</p>');
 }
 function render(){
    const r=row(),tab=state.tab;
    for(const s of $$('section'))s.hidden=s.id!==tab;
    $('#chooser').hidden=['result','harness'].includes(tab);
    $('#choice').hidden=!['lab','dock'].includes(tab);
    $('#origin').hidden=!$('#choice').hidden;
    txt('origin','Ветвь '+r.id.toUpperCase()+' · '+names[r.tag]+' · Такт 15 103');
    for(const key in state)for(const btn of $$('button[data-'+key+']'))btn.setAttribute('aria-pressed',String(btn.dataset[key]===state[key]));
    home(r);handover(r);timeline();
 }
 html('totals',table(['Линия','Старт','После 40','После 320','Обучение','Перенос','Оба'],list.map(r=>[r.id.toUpperCase()+' · '+names[r.tag]+' → '+names[r.next],...r.exams.map(e=>fmt(e.avg)),sign(r.learned),sign(r.passed),sign(r.joint)]))+
    '<p>Здесь потери за ход. Нужно пройти обе проверки в трёх линиях с обоими направлениями. Прошли '+p.counts.joint+' из 4. В двух случаях автор не оставил записку, поэтому отдельную пользу его текста оценить невозможно.</p>'+
    table(['Условия','A0','A1','C1','D1'],[['lamp','switch','Смена модели'],['dock','same','Смена среды'],['dock','switch','Обе смены'],['dock','local','Преемник Qwen']].map(([env,mode,title])=>[title,...list.map(r=>fmt(r.transfer[env][mode].own.avg))]))+
    '<p class="hint">При любой смене работает новый сеанс. В порту две цены и другой набор ситуаций. Значения для разных сред напрямую не сопоставимы.</p>');
 html('tradeoff',table(['На 3 200 ходах','Проверки','Пропуски','Потери'],rank.map((s,k)=>[s,fmt(total('stops',k)),fmt(total('miss',k)),fmt(total('loss',k))]))+
    '<p>Все три стратегии проиграны на одних и тех же последних 800 ходах каждой линии. Сокращение затрат сопровождалось ростом ошибок. Этот результат зависит от цены промаха.</p>');
 function reprice(){
    const x=+$('#price').value,start=total('spent',0)+x*total('miss',0),end=total('spent',2)+x*total('miss',2);
    html('reprice',pair('Цена одной ошибки',x)+bar('Первое правило',start,Math.max(start,end),'base')+bar('Последнее правило',end,Math.max(start,end),end>start?'hot':'')+
       '<p>'+(start===end?'Потери равны.':(start>end?'Последнее':'Первое')+' правило дешевле на '+fmt(Math.abs(start-end))+'.')+' Это пересчёт тех же действий. Кедры не выбирали новое правило при изменённой цене.</p>');
 }
 $('#price').oninput=reprice;
 $('#reset').onclick=()=>{$('#price').value='10';reprice()};
 reprice();
 document.addEventListener('click',event=>{
    const btn=event.target.closest('button');
    if(!btn)return;
    for(const key of Object.keys(state))if(key in btn.dataset){stop();state[key]=btn.dataset[key];render();return}
    if('flip' in btn.dataset){state.pattern=String(Number(state.pattern)^(4>>Number(btn.dataset.flip)));render()}
 });
 const set=n=>{$('#time').value=String(n);timeline();if(n>=1120)stop()};
 $('#play').onclick=()=>{if(timer)return stop();if(+$('#time').value===1120)set(1);txt('play','Пауза');timer=setInterval(()=>set(+$('#time').value+1),90)};
 $('#time').oninput=()=>{stop();timeline()};
 $('#step').onclick=()=>{stop();set(Math.min(1120,+$('#time').value+1))};
 $('#start').onclick=()=>{stop();set(1)};
 $('#end').onclick=()=>{stop();set(1120)};
 render();
}
boot().catch(err=>{txt('error','Не удалось открыть журнал. '+err.message);console.error(err)});
