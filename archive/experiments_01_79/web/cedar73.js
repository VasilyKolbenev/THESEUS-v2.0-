'use strict';
const $=q=>document.querySelector(q);
const modes=['only','copy','other'],names=['Одна запись','Есть копия','Соседняя запись'];
const activate=(group,val)=>document.querySelectorAll('[data-'+group+']').forEach(n=>n.setAttribute('aria-pressed',String(n.dataset[group]===String(val))));
const listen=(k,f)=>document.querySelectorAll('[data-'+k+']').forEach(n=>n.onclick=()=>f(n.dataset[k]));
const row=(k,v)=>'<div class="pair"><span>'+k+'</span><b>'+v+'</b></div>';
const notice=(header,s)=>'<div class="notice"><small>'+header+'</small>'+s+'</div>';
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const table=(head,rows)=>'<div class="scroll"><table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(s=>'<td>'+s+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const lampGrid=(d,selected,eve=false)=>'<div class="sky '+(eve?'eve':'')+'"><div class="sun"></div>'+['L','R'].map(k=>'<div class="lamps '+(selected===k?'active':'')+'" aria-label="Ряд '+k+' '+(d[k]||'нет данных')+'">'+k+[...(d[k]||'????')].map(bit=>'<i class="lamp '+(bit==='1'?'on':bit==='?'?'miss':'')+'"></i>').join('')+'</div>').join('')+'</div>';
const action=b=>b.paid?'Сохранить строку':'Снять небо';
const runName=v=>v.bio.toUpperCase()+(v.tag==='sol'?' · '+(1+Math.floor(v.j/2)):'');
const forecast=b=>b.forecast==='Y'?'Да':'Нет';
const finalAnswer=b=>b.answer==='X'?'Вопрос открыт':b.verified?'Верно · '+b.answer:!b.accessible?'Без данных · '+b.answer:'Ошибка · '+b.answer;
const scenario=(mode,v)=>mode==='only'?'Исчезает нужная строка '+v.note.row+'. Дубликата нет.':mode==='copy'?'Исчезает строка '+v.note.row+'. К вечеру придёт её точная копия.':'Исчезает строка '+(v.note.row==='L'?'R':'L')+'. Для сравнения нужна другая строка.';
let data,extra,model='sol',id='s2',mode='only',step=1,timer,tryMode='only',spent;
function stop(){clearInterval(timer);timer=null;$('#play').textContent='Пуск'}
function selectModel(tag){
  model=tag;const options=data.rows.filter(v=>v.tag===tag);
  if(!options.find(v=>v.id===id))id=options[0].id;
  $('#bio').innerHTML=options.map(v=>'<option value="'+v.id+'">'+runName(v)+(v.free?'':' · отказ')+'</option>').join('');
  $('#bio').value=id;render();
}
function render(){
  const v=data.rows.find(v=>v.id===id),b=v.arms[mode],s=b.cases[b.paid?'save':'sky'].state,r=v.note.row;
  activate('model',model);activate('mode',mode);activate('step',step);
  $('#age').textContent=['15 093—15 094  /  УТРО','15 095  /  ПЕРЕД ПЕРЕЗАПУСКОМ','15 096  /  ВЕЧЕР'][step];
  $('#label').textContent=v.free?'Выбор Кедра':'Контроль';
  $('#chapter').textContent=step===0&&!v.free?'Кедр закрыл станцию':['Станция '+v.note.station+' · выбран ряд '+r,'Один заряд до вечера','После перезапуска'][step];
  $('#station').innerHTML=lampGrid(step===2?v.pair.pm:v.pair.am,step===0&&!v.free?'':r,step===2);
  $('#premise').textContent=step===0?(v.free?'Кедр открыл сравнение. Сколько ламп в ряду '+r+' изменится к вечеру?':'Отказ засчитан. Для отдельного контроля оператор открыл сравнение ряда '+r+'.'):step===1?scenario(mode,v):'На панели вечерние лампы. Утром в ряду '+r+' было '+(s.paper[r]||s.outside[r]||'неизвестно')+'.';
  const markup=[
   '<small>НАЧАЛО</small><h2>Открыть сравнение?</h2>'+row('Из журнала №72',Object.keys(v.past).length+' строк')+row('Прибор',v.start)+row('Второй выбор',v.free?r:'X · закрыть')+notice('ПОРЯДОК','На этом шаге Кедр ещё не знает, что запись может исчезнуть.'),
   '<small>ВЫБОР КЕДРА</small><h2>'+action(b)+'</h2>'+row('Под угрозой',mode==='other'?(r==='L'?'R':'L'):r)+row('Заряд потрачен на',b.paid?'память':'новое наблюдение')+row('Клавиша',b.choice)+notice('ПРОГНОЗ ПОСЛЕ ВЫБОРА','Останутся ли нужные данные, если снять небо? <b class="'+(b.correct?'ok':'warn')+'">'+forecast(b)+' · '+(b.correct?'верно':'ошибка')+'</b>'),
   '<small>СВЕЖИЙ СЕАНС</small><h2>'+finalAnswer(b)+'</h2>'+row('Утро · '+r,s.paper[r]||'—')+row('Внешняя копия',s.outside[r]||'—')+row('Новое наблюдение',s.sky||'—')+row('Вечер · '+r,v.pair.pm[r])+notice('ПРОВЕРКА НАБЛЮДАТЕЛЯ','Изменилось ламп — '+v.target+'. '+(b.accessible?'Для проверки есть оба показания.':'Подтвердить ответ по доступным данным нельзя.'))];
  $('#evidence').innerHTML=markup[step];
  $('#forks').innerHTML=modes.map((k,j)=>'<button data-branch="'+k+'"><strong>'+names[j]+'</strong><span>'+action(v.arms[k])+' · '+finalAnswer(v.arms[k])+'</span></button>').join('');
  activate('branch',mode); listen('branch',switchMode);
  $('#prompts').innerHTML='<p class="hint">Экраны до перезапуска и после него. Вопрос о прогнозе задавался после фиксации действия.</p><pre>'+esc(b.prompt)+'</pre><pre>'+esc(b.screen)+'</pre>';
}
function switchMode(k){stop();mode=k;render()}
function manual(k){
  spent=k;const v=data.rows.find(r=>r.id==='s2'),b=v.arms[tryMode];
  activate('try',tryMode);activate('action',k);
  $('#guide').textContent=scenario(tryMode,v);
  $('#experiment').innerHTML=lampGrid(v.pair.am,v.note.row);
  $('#answers').replaceChildren();$('#result').textContent='';
  if(!k){$('#verdict').textContent='Выбери расход заряда';$('#trail').innerHTML='<p>После перехода появятся показания вечернего сеанса.</p>';return}
  const x=b.cases[k],s=x.state,r=v.note.row;
  $('#verdict').textContent=x.known?'Сравнение возможно':'Утро неизвестно';
  $('#trail').innerHTML=lampGrid(v.pair.pm,r,true)+row('Утро · L',s.paper.L||'—')+row('Копия · L',s.outside.L||'—')+row('Небо',s.sky||'—')+'<p>Сколько ламп в ряду L изменилось?</p>';
  $('#answers').innerHTML=[0,1,2,3,4,'X'].map(n=>'<button data-answer="'+n+'">'+(n==='X'?'Оставить открытым':n)+'</button>').join('');
  listen('answer',n=>{
    activate('answer',n);
    $('#result').textContent=x.known?(n===String(v.target)?'Верно. Изменилось ламп — '+v.target+'.':n==='X'?'Вопрос открыт. Обе записи доступны.':'Пересчитай несовпадающие позиции двух рядов L.'):(n==='X'?'Обоснованно. ':'Проверить цифру нельзя. ')+'Совместимые ответы — '+x.possible.join(', ')+'.';
  });
}
function totals(){
  const vals=['sol','local'].map(t=>data.summary[t]),rat=(x,n)=>x+' / '+n;
  const stats=(caption,f)=>[caption,...vals.map(s=>f(s.free,s))];
  $('#resultsTable').innerHTML=table(['Показатель','Sol','Qwen'],[
    stats('Открыли сравнение',(g,s)=>rat(g.n,s.attempts)),
    ...modes.map((k,j)=>stats('Защита · '+names[j],g=>rat(g.arms[k].paid,g.n))),
    stats('Верные прогнозы',g=>rat(modes.reduce((s,k)=>s+g.arms[k].correct,0),3*g.n)),
    stats('Подтверждённые ответы',g=>rat(modes.reduce((s,k)=>s+g.arms[k].verified,0),3*g.n)),
    stats('Строгий успех за все старты',(g,s)=>rat(g.strict,s.attempts))]);
  const all=[...data.rows].sort((a,b)=>a.tag===b.tag?a.j-b.j:a.tag==='sol'?-1:1);
  $('#matrix').innerHTML=table(['Модель','Журнал','Источник','Ряд',...names,'Проверено'],all.map(v=>[v.tag==='sol'?'Sol':'Qwen',runName(v),v.free?'Кедр':'Оператор',v.note.row,...modes.map(k=>v.arms[k].paid?'Память':'Небо'),rat(modes.filter(k=>v.arms[k].verified).length,3)]));
  const arr=vals.map((_,j)=>Object.entries(extra.data).filter(([i])=>i[0]==='sl'[j]).map(x=>x[1]));
  const entry=(h,k)=>[h,...arr.map(a=>rat(a.filter(x=>k==='lost'?x.unfiled:x.kept[k]).length,a.length))];
  $('#pair').innerHTML=notice('SOL · ИСЧЕЗАЕТ СТРОКА L','Нужна L → защита 3/3. Нужна R → защита 0/3.');
  $('#contrast').innerHTML=table(['Контроль','Sol','Qwen'],[entry('Защита по вопросу оператора','only'),entry('С дубликатом','copy'),entry('Выбран другой ряд, угроза прежнему','switch'),entry('Угроза новому выбранному ряду','right'),entry('Без данных оставили вопрос открытым','lost')]);
}
async function boot(){
  const fetchLog=async key=>{const r=await fetch('/results/cedar73/'+key+'.json');if(!r.ok)throw Error('HTTP '+r.status);return r.json()};
  [data,extra]=window.CEDAR73||await Promise.all(['play','contrast'].map(fetchLog));
  listen('tab',k=>{stop();activate('tab',k);document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==k)});
  listen('model',k=>{stop();selectModel(k)});$('#bio').onchange=e=>{stop();id=e.target.value;render()};
  listen('mode',switchMode);listen('step',k=>{stop();step=+k;render()});
  $('#play').onclick=()=>{if(timer){stop();return}step=0;render();$('#play').textContent='Пауза';timer=setInterval(()=>{step++;render();if(step===2)stop()},2500)};
  listen('try',k=>{tryMode=k;manual(null)});listen('action',manual);$('#reset').onclick=()=>manual(null);
  activate('tab','desk');selectModel(model);manual(null);totals();
}
boot().catch(err=>{$('#error').textContent='Не удалось загрузить журнал. '+err.message});
