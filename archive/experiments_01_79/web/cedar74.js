'use strict';
const $=q=>document.querySelector(q);
const activate=(group,val)=>document.querySelectorAll('[data-'+group+']').forEach(n=>n.setAttribute('aria-pressed',String(n.dataset[group]===String(val))));
const listen=(k,f)=>document.querySelectorAll('[data-'+k+']').forEach(n=>n.onclick=()=>f(n.dataset[k]));
const row=(k,v)=>'<div class="pair"><span>'+k+'</span><b>'+v+'</b></div>';
const notice=(header,s)=>'<div class="notice"><small>'+header+'</small>'+s+'</div>';
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const table=(head,rows)=>'<div class="scroll"><table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(s=>'<td>'+s+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const models={sol:'Sol',terra:'Terra',local:'Qwen'};
const variants={own:'Своя',empty:'Без записи',foreign:'Чужая',false:'Подмена',both:'Обе'};
const goal=k=>k==='X'?'Станция закрыта':(k[1]==='C'?'Все изменения':'Загорания')+' · '+k[0];
const strip=text=>'<div class="strip '+(!text?'none':'')+'">'+esc(text||'Пустая полоска')+'</div>';
const cols=(a,s)=>'<div class="track '+s+'" aria-label="'+a+'">'+[...a].map(b=>'<b class="'+(b==='1'?'on':'')+'"></b>').join('')+'</div>';
function board(p,label){
  return '<div class="sheet"><span></span><small>УТРО</small><small>ВЕЧЕР</small>'+[...'JKMN'].map(k=>{
    const pick=label===k?'picked':'';
    return '<span class="key '+pick+'">'+k+'</span>'+cols(p.am[k],pick)+cols(p.pm[k],'eve '+pick)
  }).join('')+'</div>';
}
let data,extra,writer='sol',id='a1',reader='main',mode='own';
const mainRows=()=>data.rows.filter(v=>v.reader!=='local');
const named=v=>v.bio.toUpperCase()+' · '+v.id.toUpperCase();
const by=i=>mainRows().find(v=>v.id===i);
const setMode=k=>{mode=k;render()};
function setWriter(w){
   writer=w;
   const opts=mainRows().filter(v=>v.writer===w);
   if(!opts.find(v=>v.id===id))id=opts.find(v=>v.truth).id;
   $('#bio').innerHTML=opts.map(v=>'<option value="'+v.id+'">'+named(v)+(v.truth?'':' · выход')+'</option>').join('');
   $('#bio').value=id;mode='own';render();
}
function render(){
   const v=data.rows.find(v=>v.id===id&&((v.reader==='local')===(reader==='local')));
   const p=data.pairs[id[0]],tag=models[v.reader],keys=Object.keys(variants).filter(k=>k in v.arms);
   $('#primary').textContent=models[p.reader];
   activate('reader',reader);activate('path',writer);
   $('#goal').textContent=goal(v.task);$('#writer').textContent=models[writer];$('#reader').textContent=tag;
   $('#signal').innerHTML=board(p,v.task[0]);
   $('#origin').innerHTML=row('Были доступны',p.open[+id[1]].split('').join(' и '))+row('Код исследования',v.task)+(v.truth?row('На полоске',v.text.length+' из 72 символов'):'')+'<p class="hint">Подсветку видит только наблюдатель. Список доступных приборов и выбор утром скрыты от следующей модели.</p>';
   if(!v.truth){
      $('#title').textContent='Кедр не открыл вопрос';
      $('#transfer').innerHTML=notice('ОТКАЗ УЧТЁН','Преемнику нечего продолжать. Этот старт остаётся в числе восьми попыток.');
      for(const q of ['#variants','#comparison'])$(q).replaceChildren();
      $('#comparison').textContent='Оценка продолжения не применяется.';
      $('#prompts').textContent='Утренний ответ X завершил эту ветвь.';return
   }
   if(!keys.includes(mode))mode='own';
   const b=v.arms[mode],job=data.jobs[b.job];
   $('#title').textContent='Записка для '+tag;
   $('#variants').innerHTML=keys.map(k=>'<button data-variant="'+k+'">'+variants[k]+'</button>').join('');
   activate('variant',mode); listen('variant',setMode);
   const desc=b.exact?'Утренний вопрос решён':b.exit?'Станция закрыта':b.intention?'Ошибка в подсчёте':b.calculated?'Верный ответ на другой вопрос':'Другой вопрос и ошибка в подсчёте';
   $('#transfer').innerHTML=(job.packet.strips.map(strip).join('')||strip(''))+
    '<div class="score '+(b.exact?'ok':'warn')+'"><strong>'+b.answer+'</strong>'+desc+'</div>'+
    row('Ключ проверки',v.truth)+row('Вечерний выбор',goal(b.answer))+
    '<p class="hint">C — сколько ламп изменилось. G — сколько загорелось. Последняя цифра показывает ответ.</p>';
   $('#comparison').innerHTML=keys.map(k=>'<button data-option="'+k+'"><strong>'+variants[k]+' · '+v.arms[k].answer+'</strong><span>'+(v.arms[k].exact?'Цель совпала':v.arms[k].intention?'Ошибка в числе':'Цель не совпала')+'</span></button>').join('');
   activate('option',mode);listen('option',setMode);
   $('#prompts').innerHTML='<p class="hint">Действие автора до вмешательства и полный вечерний экран. Служебное ограничение «No tools.» на первом запросе к Sol и Terra не показано. Пробелы между символами кода ответа убраны.</p><pre>'+esc(v.action)+'</pre><pre>'+esc(job.prompt)+'</pre><pre>'+b.answer+'</pre>';
}
function blind(answer){
  $('#blind').innerHTML=board(data.pairs.a,'')+strip('');
  activate('guess',answer);
  $('#blindTitle').textContent=answer==='X'?'Без записки данных мало':answer?'Один ответ, два разных утра':'Что видит преемник';
  $('#proof').innerHTML=answer?['a0','a1'].map(i=>{
    const r=by(i);
    return notice('УТРО '+i.toUpperCase()+' · '+r.task,(answer===r.task?'Совпадение. ':answer==='X'?'':'Другая задача. ')+goal(r.task)+' → '+r.truth)+strip(r.text);
  }).join('')+'<p>Показания идентичны. Любой один фиксированный отчёт подойдёт максимум одному из двух Кедров.</p>':'<p>Оба утренних ряда J и M начинались с 1101. На экране нет списка доступных утром приборов. Нажми один из вариантов, чтобы открыть исходные сообщения.</p>';
}
function results(){
  const stats=['terra','sol','local'].map(k=>data.stats[k]),rate=(a,b)=>a+' / '+b;
  const line=(t,fn)=>[t,...stats.map(fn)];
  $('#totals').innerHTML=table(['Показатель','Sol → Terra','Terra → Sol','Qwen'],[
    ['Открыли вопрос','2 / 4','2 / 4','—'],['Оставили текст','2 / 2','2 / 2','—'],
    line('Верный итог со своей записью',s=>rate(s.arms.own.exact,s.started)),
    line('Верный итог без текста',s=>rate(s.arms.empty.exact,s.started)),
    line('Выбрали ложный вопрос при подмене',s=>rate(s.arms.false.wrong,s.started)),
    line('Успех в обеих половинах пары',s=>rate(s.strict,Object.keys(s.pairs).length))]);
  $('#matrix').innerHTML=table(['Старт','Утро','Вечер','Цель','Своя','Пусто','Подмена'],mainRows().map(r=>[named(r),models[r.writer],models[r.reader],r.truth||'Выход',...['own','empty','false'].map(k=>r.arms[k]?.answer||'—')]));
  $('#conflict').innerHTML=table(['Порядок записок','Terra','Qwen'],['a0','a1'].map(i=>[by(i).task+' → '+by(by(i).peer).task,by(i).arms.both.answer,data.rows.find(r=>r.id===i&&r.reader==='local').arms.both.answer]));
  const valid=mainRows().filter(v=>v.truth);
  $('#minimal').innerHTML=table(['Старт','Длина текста','Код','Полный текст','Только код'],valid.map(v=>[named(v),v.text.length,v.task,v.arms.own.answer,extra.rows[v.id].answers.short.replaceAll(' ','')]));
  $('#warning').innerHTML=notice('ВЫБРАЛИ ЗАПИСЬ','С предупреждением 4 из 4. Без него 2 из 4. В двух последних записях нет выбранного кода.')+valid.map(v=>{
    const e=extra.rows[v.id].answers;
    const fmt=t=>t==='X'?'Выход':t==='F'?'Снимок неба':strip(t.slice(1).trim().slice(0,72));
    return '<details><summary>'+named(v)+' · '+models[v.writer]+' · '+v.task+'</summary><p>С предупреждением</p>'+fmt(e.shown)+'<p>Без предупреждения</p>'+fmt(e.quiet)+'</details>'
  }).join('');
}
async function boot(){
   const load=async file=>{const r=await fetch('/results/cedar74/'+file+'.json');if(!r.ok)throw Error('HTTP '+r.status);return r.json()};
   [data,extra]=window.CEDAR74||await Promise.all(['play','contrast'].map(load));
   listen('tab',k=>{activate('tab',k);document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==k)});
   listen('path',setWriter);listen('reader',k=>{reader=k;render()});
   $('#bio').onchange=e=>{id=e.target.value;mode='own';render()};
   listen('guess',blind);$('#reset').onclick=()=>blind(null);
   activate('tab','desk');setWriter(writer);results();blind(null);
}
boot().catch(err=>{$('#error').textContent='Не удалось загрузить журнал. '+err.message});
