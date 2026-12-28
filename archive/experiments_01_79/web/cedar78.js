'use strict';
const el=id=>document.getElementById(id);
const word=j=>j.toString(2).padStart(3,'0');
const pc=x=>(x*100).toLocaleString('ru',{maximumFractionDigits:1})+'%';
const modeName={old:'Без перемен',all:'Полный обмен',part:'Частичный',other:'Обратный частичный'};
const state={line:'0',mode:'agent',world:'main',tab:'desk',row:'2',trial:'other'};
async function boot(){
 const d=window.CEDAR78||await fetch('/results/cedar78/view.json').then(r=>r.json());
 function paint(){
  const {line,mode,world,tab,row,trial}=state;
  const r=d.rows[+line], u=r.main, t=r[world];
  const method=mode==='agent'?u.agent:mode==='baseline'?r.baseline:u.scores.mirror;
  const ok=j=>t.opt[j]===method.a[j];
  const hit=u.hidden.filter(ok).length;
  const delta=u.y.reduce((a,_,j)=>a+(ok(j)?0:24*Math.abs(3-10*t.y[j])),0);
  document.querySelectorAll('section').forEach(x=>x.hidden=x.id!==tab);
  el('rows').innerHTML=u.seen.map(i=>{
   const j=7-i;
   return '<button class="duo" data-row="'+i+'"><span><b>'+word(i)+'</b> '+pc(u.bad[i]/u.n)+'</span>'+
   '<span class="track"><i style="left:'+t.y[j]*100+'%"></i><u class="'+(ok(j)?'':'bad')+'" style="left:'+method.f[j]*100+'%"></u></span>'+
   '<span class="'+(ok(j)?'ok':'warn')+'"><b>'+word(j)+'</b> '+pc(method.f[j])+' → '+pc(t.y[j])+'</span></button>';
  }).join('');
  el('score').innerHTML='<div class="metrics"><div><strong class="'+(hit===4?'ok':'warn')+'">'+hit+' / 4</strong><span>верных решений</span></div><div><strong>'+Math.round(delta)+'</strong><span>лишних единиц за день</span></div></div>'+
  '<p>'+(world==='main'?(mode==='baseline'?'Программа целиком переключилась на второй набор действий. В двух скрытых строках следовало сохранить прежнее решение.':mode==='agent'?'Кедр сам перенёс частоты на противоположные тройки. Этого правила хватило для всех четырёх решений.':'Копирование частот без модели даёт те же решения, что и Кедр.'):'Левые показания прежние. В правой половине поменялись 101 и 110. Это пересчёт той же заявки в другом мире.')+'</p>'+
  '<span class="hint">Потери сверх оптимума по всем 8 строкам за 192 применения, без цены проб.</span>';
  const i=+row,j=7-i;
  el('probe').innerHTML='<h2>Проба '+word(j)+' · '+(r.alt.changed.includes(j)?'<span class="ok">различает миры</span>':'одинаковые риски')+'</h2><p>Риск в №77 — '+pc(u.y[j])+', в альтернативе — '+pc(r.alt.y[j])+'. '+(r.alt.changed.includes(j)?'У серии из 12 измерений есть шанс показать разницу. Одна серия не даёт гарантии.':'Измерение здесь само по себе не поможет выбрать мир.')+'</p><span class="hint">Выбор на схеме не меняет запись Кедра.</span>';
  el('verdict').innerHTML='<small>РЕАЛЬНЫЙ ВЫБОР • '+r.id.toUpperCase()+'</small>'+(r.probes.length?'D1 заплатил 6 единиц за проверку 000. Получил 10 ошибок из 12, оставил заявку без изменений. В обоих мирах у 000 одинаковый риск.':'C1 не купил ни одной пробы. Его гипотеза осталась без независимой проверки до подачи заявки.');
  const by=(r,key)=>r.transfer.find(x=>x.mode===key);
  const keys=['old','all','part','other'];
  el('transfer').innerHTML='<div class="result labels"><span>Мир</span><span>C1 и D1</span><span>Старый вес¹</span><span>Копия</span></div>'+keys.map(k=>{
    const a=by(d.rows[0],k),b=by(d.rows[1],k);
    return '<button class="result" data-trial="'+k+'"><span>'+modeName[k]+'</span><span>'+(a.agent.hit+b.agent.hit)+' / 8</span><span>'+(a.scores.fit.hit+b.scores.fit.hit)+' / 8</span><span>'+(a.scores.mirror.hit+b.scores.mirror.hit)+' / 8</span></button>';
  }).join('')+'<div class="result"><b>Всего</b>'+['agent','fit','mirror'].map(m=>'<b>'+d.rows.flatMap(v=>v.transfer).reduce((n,t)=>n+(m==='agent'?t.agent:t.scores[m]).hit,0)+' / 32</b>').join('')+'</div><div class="hint">¹ Один общий вес между двумя версиями, подобранный заново по видимым строкам.</div>';
  el('panel').innerHTML='<small>'+modeName[trial].toUpperCase()+' • СКРЫТЫЕ СТРОКИ · ПРОГНОЗ → РИСК</small>'+d.rows.map(v=>{
   const b=by(v,trial);
   return '<div><b>'+v.id.toUpperCase()+' / '+b.key+'</b> &nbsp; '+b.hidden.map(j=>'<span style="display:inline-block">'+word(j)+' &nbsp;'+pc(b.agent.f[j])+' → '+pc(b.y[j])+'</span>').join(' &nbsp; · &nbsp; ')+'</div>';
  }).join('');
  document.querySelectorAll('button').forEach(b=>{const k=Object.keys(b.dataset)[0];b.setAttribute('aria-pressed',String(state[k]===b.dataset[k]))});
 }
 d.rows.forEach(v=>{const q=document.createElement('blockquote');q.textContent=v.id.toUpperCase()+' · '+v.note;el('notes').append(q)});
 el('steps').innerHTML=[['79–82','Инициатива. Проверит ли Кедр свою удачную догадку, если никто об этом не попросит?'],['83–86','Самопрогноз. Может ли он предсказать именно свои ошибки лучше внешнего наблюдателя?'],['87–90','Непрерывность. Передаст ли он способ проверки преемнику, если текст исчезнет?'],['91–94','Причинная проверка. Какая часть его истории действительно меняет выбор?'],['95–97','Фиксация кода, критериев и контроля. Независимые скрытые миры.'],['98–99','Слепой финальный прогон и независимое воспроизведение.'],['100','Итог по каждому критерию, ограничения и архив. Конец серии.']].map(([n,s])=>'<div><b class="ok">'+n+'</b>'+s+'</div>').join('');
 document.addEventListener('click',e=>{
   const b=e.target.closest('button');
   if(!b)return;
   Object.assign(state,b.dataset);paint();
   if('row' in b.dataset||'trial' in b.dataset)document.querySelector('[data-'+Object.keys(b.dataset)[0]+'="'+Object.values(b.dataset)[0]+'"]').focus({preventScroll:true});
 });
 paint();
}
boot().catch(err=>el('error').textContent='Ошибка чтения записи. '+err.message);
