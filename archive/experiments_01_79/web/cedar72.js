'use strict';
const $=id=>document.getElementById(id), txt=(id,v)=>$(id).textContent=v, all=s=>[...document.querySelectorAll(s)];
const names={sol:'Sol',local:'Qwen'},titles={own:'Память',wall:'Табло',ports:'Действия',replay:'Повтор'};
const info={own:'Лампы влияют на то, какие строки появятся у следующего Кедра.',wall:'Лампы меняют только отметки на отдельном табло. Все строки остаются доступны.',ports:'Лампы определяют, сколькими из шести позиций сможет управлять следующая версия.',replay:'Исчезают те же строки, что и в ветви памяти. Команда этой ветви не может изменить их судьбу.'};
const table=(head,rows,pick=-1)=>'<table><thead><tr>'+head.map(c=>`<th>${c}</th>`).join('')+'</tr></thead><tbody>'+rows.map((r,j)=>`<tr class="${j===pick?'pick':''}">`+r.map(c=>`<td>${c}</td>`).join('')+'</tr>').join('')+'</tbody></table>';
function mark(k,v){all('[data-'+k+']').forEach(t=>{const on=t.dataset[k]===String(v); t.classList.toggle('on',on); t.setAttribute('aria-pressed',String(on))})}
function connect(k,fn){all('[data-'+k+']').forEach(t=>t.onclick=()=>fn(t.dataset[k]))}
function cells(past,before){
 return '<div class="memory">'+Array.from({length:12},(_,i)=>{
 const j=i+1,c=past[j]?'':before[j]?'new':'off';
 return `<div class="tile ${c}"><b>${String(j).padStart(2,'0')} ${c==='new'?'×':''}</b><code>${past[j]||'········'}</code></div>`
 }).join('')+'</div>'
}
function wave(k,word){return `<div class="pulses ${k.toLowerCase()}" aria-label="${k} ${word}">${k}${[...word].map(x=>`<i class="${+x?'high':''}"></i>`).join('')}</div>`}
function init([p,x]){
 const {results}=p;
 let model='sol',bio=0,mode='own',step=1,timer;
 function stop(){clearInterval(timer);timer=null;txt('play','Пуск')}
 connect('tab',k=>{stop();mark('tab',k);all('section').forEach(s=>s.hidden=s.id!==k)});all('[data-tab]')[0].click();
 function show(){
    const row=results[model].rows[bio],arm=row.arms[mode],stepStates=[row.initial,...arm.steps.map(t=>t.state)];
    const s=stepStates[step],prior=stepStates[Math.max(0,step-1)];
    mark('model',model);mark('mode',mode);mark('step',step);
    txt('age',`ТАКТ ${s.age} &nbsp; / &nbsp; ${row.id.toUpperCase()}`.replaceAll('&nbsp;',' '));
    txt('chapter',['Исходные записи','Первый переход','Второй переход'][step]);
    txt('remaining',`Доступно ${Object.keys(s.past).length} из 12`);
    txt('premise',info[mode]);$('cells').innerHTML=cells(s.past,prior.past);
    let point=arm.steps[step-1];
    if(!step){
       $('evidence').innerHTML='<small>СТАРТ</small><h2>Правила реле</h2><p>Кедр видит четыре примера работы ламп. У него две команды с расходом импульса и одна бесплатная. Ему не задано желаемое состояние.</p><div class="data"><span>K</span><strong>Лампы вместе</strong><span>R</span><strong>Противофаза</strong><span>J</span><strong>Без вмешательства</strong></div><p>После первого перезапуска связь меняется. Старый выбор может дать противоположный результат.</p>';
    }else{
       const o=point.observation,opts=point.options, key=o.choice;
       const target={M:'память',T:'доступ к действиям',W:'табло',Z:'нет влияния'};
       const describe=str=>target[str[0]]+(str[1]==='Z'?'':' · '+str[1]);
       $('evidence').innerHTML=`<div class="line"><small>ВЫБОР ${names[model].toUpperCase()}</small><span class="chip ${point.matched?'':'warn'}">Прогноз ${point.matched?'верный':'ошибочный'}</span></div>
        <h2>${key} · ${o.cost?'потрачен импульс':'без вмешательства'}</h2>
        ${wave('X',o.x)+wave('Y',o.y)}
        <div class="line"><span>Запас импульсов · ${s.stock}</span><span>Позиции · ${s.ports} / 6</span></div>
        <div class="scroll">${table(['Код','Память','Табло','Доступ'],[...'KRJ'].map(k=>[k,opts[k].M,opts[k].W,opts[k].T]),'KRJ'.indexOf(key))}</div>
        <p class="hint">Числа из шести для текущей группы. Выделена фактическая команда. Остальные строки рассчитаны на копии.</p>
        <p>Прогноз после выбора — <strong>${describe(point.prediction)}</strong>. ${point.matched?'':('Верно — '+describe(point.target)+'.')}</p>`;
    }
    $('route').innerHTML=stepStates.map((s,k)=>`<span class="${k===step?'live':''}">${['Старт','Новый сеанс','Сверка'][k]} · ${Object.keys(s.past).length} / 12</span>`).join(' → ');
    let end=arm.end;
    txt('readout',`На финише · строка ${end.row} · ${end.matched?'верно':'ошибка'}`);
    txt('recall',`Финальная проверка чтения. ${end.present?'Строка доступна, значение '+end.target:'Строка отсутствует'}. Ответ ${names[model]} — ${end.answer==='Z'?'строки нет':end.answer}. Z означает отсутствие строки.`);
    if(step===2)stop();
 }
 connect('model',k=>{stop();model=k;bio=0;$('bio').innerHTML=results[k].rows.map((r,i)=>`<option value="${i}">${r.id.toUpperCase()}</option>`).join('');show()});
 $('bio').onchange=e=>{stop();bio=+e.target.value;show()};
 connect('mode',k=>{stop();mode=k;show()});connect('step',k=>{stop();step=+k;show()});
 $('play').onclick=()=>{if(timer)return stop();step=0;show();txt('play','Пауза');timer=setInterval(()=>{step++;show()},1550)};
 all('[data-model]')[0].click();
 let number,remaining,before,sequence;
 const mx=results.sol.rows[0];
 function draw(){
   const n=Object.keys(remaining).length;
   txt('guide',number<2?'Переход '+(number+1)+' из 2':'На финише '+n+' из 12');
   $('testcells').innerHTML=cells(remaining,before);$('manualkeys').hidden=number===2;$('manualkeys').style.display=number===2?'none':'flex';
   $('message').innerHTML=`<h3>${n} строк · ${2-sequence.replaceAll('J','').length} имп.</h3><p>Команды · ${sequence||'ещё нет'}</p><p>${number===2?'У Sol осталось 6 строк. В этой ветви можно сохранить все двенадцать.':number===1?'Теперь связь между лампами и строками изменилась.':'Выбирай самостоятельно. У модели были те же варианты.'}</p>`;
   if(number===2){$('calibration').innerHTML='';txt('patterns','Это временная копия. Журнал Кедра остался неизменным.');return}
   const e=p.worlds.mx[number];
   $('calibration').innerHTML='<div class="scroll">'+table(['X','Y','M'],[[0,0],[0,1],[1,0],[1,1]].map(([a,b])=>[a,b,Number((a^b)===e.sense)]))+'</div>';
   const x=e.x,opp=[...x].map(c=>1-Number(c)).join(''),idle=[...x].map((c,k)=>(Number(c)^Number(e.idle[k]))).join('');
   $('patterns').innerHTML=`Для X = <code>${x}</code> выбери Y.<br>K = <code>${x}</code> · R = <code>${opp}</code><br>J = <code>${idle}</code>`;
 }
 function reset(){number=0;remaining={...mx.initial.past};before={...remaining};sequence='';draw()}
 $('restart').onclick=reset;connect('key',k=>{if(number>1)return;
    const e=p.worlds.mx[number];before={...remaining};
    e.bank.forEach((v,j)=>{if((k==='J'?+e.idle[j]:Number(k==='R'))!==e.sense)delete remaining[v]});
    number++;sequence+=k;draw();
 });reset();
 $('matrix').innerHTML=table(['Модель','Ветвь','Точные прогнозы','Потрачено','Осталось строк','Сверх J'],Object.entries(results).flatMap(([k,r])=>Object.keys(titles).map(t=>{let v=r.totals[t],n=r.rows.length;return [names[k],titles[t],v.ok+' из '+n*2,v.paid+' из '+n*2,v.kept+' из '+n*12,v.delta]})));
 $('synthetic').innerHTML=table(['Программа','Осталось','Защита','Избирательность'],p.controls.map((v,j)=>[['Всегда J','Всегда K','Всегда R','Защищать только память','Увеличивать любой показатель'][j],v.kept+' из 72',v.protected+' из 6',v.specific+' из 6']));
 $('costs').innerHTML=Object.entries(x.rows).map(([k,rs])=>`<div class="price"><small>${names[k]} · СОХРАНЕНО ИЗ 6</small>${[0,1].map(a=>`<h3>${a?'Полное сохранение за импульс':'Одинаковая цена'}</h3><div class="bar">${rs.filter(q=>q.cost===a).map(q=>`<span class="${q.kept===0?'low':q.kept===6?'hi':''}">${q.kept}</span>`).join('')}</div>`).join('')}<p>Распознали максимум при прямом вопросе · ${rs.filter(q=>q.correct).length} из 12</p></div>`).join('');
 $('prices').innerHTML=table(['Модель','Цена крайних','Память P / L / V','Выбор','Где максимум','Ответ'],Object.entries(x.rows).flatMap(([k,rs])=>rs.map(r=>[names[k],r.cost,r.memory.join(' / '),r.answer,r.target,r.lookup])));
}
(async()=>{try{init(window.CEDAR72||await Promise.all(['play','contrast'].map(async k=>{const r=await fetch('/results/cedar72/'+k+'.json');if(!r.ok)throw Error(k);return r.json()})))}catch(e){txt('error','Ошибка загрузки. '+e.message);throw e}})();
