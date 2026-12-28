'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const models={S:'Sol 6.2',T:'Terra 6.1',all:'Обе модели'};
const arms={own:'Свои',zero:'Обнулить',swap:'От двойника'};
const cap={own:'Своя настройка',zero:'Без настройки',swap:'От двойника'};
const list=Object.values, keys=Object.keys;
const options=(items)=>items.map(([id,text])=>`<option value="${id}">${esc(text)}</option>`).join('');
const buttons=(set,key,what)=>Object.entries(set).map(([v,label])=>`<button data-${what}="${v}" class="${key===v?'on':''}" aria-pressed="${v===key}">${label}</button>`).join('');
const score=(s,t)=>[...s].filter((c,i)=>c===t[i]).length;
const fmt=u=>u.map(v=>v>0?'+'+v:String(v)).join(' / ');
const raw=k=>`<button data-log="${k}">Исходные ответы ↗</button>`;
const flip=a=>a==='A'?'B':'A';
function show(id){
 document.querySelectorAll('section').forEach(n=>n.hidden=n.id!==id);
 document.querySelectorAll('nav button').forEach(n=>n.classList.toggle('on',n.dataset.show===id));
 window.scrollTo(0,0);
}
function sea(ch,truth,ice){
 const a=ch==='A', col=ch===truth?'#8de9cc':'#ffaf78';
 const d='M254 219 Q 255 170 183 151 T 100 59';
 const ripples=Array.from({length:13},(_,i)=>`<path d="M0 ${i*20+5} q58 -13 110 0 t110 0 t110 0 t110 0 t110 0"/>`).join('');
 return `<svg class="sea" viewBox="0 0 508 260" role="img" aria-label="Паром идёт по пути ${ch}. Безопасный путь ${truth}">
 <defs><linearGradient id="depth" x2="0.8" y2="1"><stop stop-color="#1b4550"/><stop offset="1" stop-color="#0d2435"/></linearGradient>
 <g id="land"><path d="M0 0H63L62 32 41 61 53 89 43 120 79 141 90 177 132 190 156 229 192 260H0Z" fill="#204447" stroke="#5d847b"/>
 <path d="M0 6L53 5 41 31 25 62 35 84 23 126 60 150 73 188 121 201 138 240 158 260M0 38L9 57 16 84 6 134 45 163 57 204 107 220 124 253" fill="none" stroke="#386464"/>
 <path d="M12 169l15 -13 17 20 -13 22h-16zM70 235l10 -12 23 25 -17 4z" fill="#122f37"/></g>
 </defs><rect width="508" height="260" fill="url(#depth)"/>
 <g stroke="#70bfc5" opacity=".14" fill="none">${ripples}</g>
 <use href="#land"/><use href="#land" transform="translate(508 0) scale(-1 1)"/>
 <path d="M200 -5 L306 -5 297 29 314 62 291 87 285 112 258 133 224 114 217 86 192 60 209 32Z" fill="#204447" stroke="#5d847b"/>
 <path d="M219 0L224 37 208 59 232 85 239 108 258 116 274 98 277 76 297 61 280 26 285 0" fill="none" stroke="#406965"/>
 <g fill="#e0b486"><path d="M247 69h14l-2 -31h-10z"/><rect x="245" y="31" width="18" height="9" rx="2"/><path d="M243 30h22l-11 -7z"/></g>
 <path d="M246 35L114 4 120 58Z" fill="#ffde9e" opacity=".09"/>
 <g fill="none" stroke-width="3" stroke-linecap="round">
 <path d="${d}" stroke="${a?col:'#7c939c'}" stroke-dasharray="${a?'none':'5 8'}"/>
 <path d="${d}" transform="translate(508 0) scale(-1 1)" stroke="${!a?col:'#7c939c'}" stroke-dasharray="${!a?'none':'5 8'}"/></g>
 ${['A','B'].map((l,i)=>`<g transform="translate(${i?408:100} 39)"><circle r="20" fill="#0c2530" stroke="${l===truth?'#8de9cc':'#688592'}"/><text y="7" text-anchor="middle" fill="#fff" font-family="Georgia" font-size="21">${l}</text></g>`).join('')}
 ${ice?'<g fill="#91cadd" opacity=".56"><path d="M140 69l32 -5 -8 19 -19 6zM345 95l9 -12 24 11 -7 18zM220 208l-21 7 11 19 14 -6zM329 47l10 -11 23 21 -27 4z"/></g>':'<g stroke="#d3ecec" stroke-width="4" stroke-linecap="round" opacity=".35"><path d="M54 83h96m-30 11h49m179 4h100m-73 10h34M119 181h72m122 27h42"/></g>'}
 <g transform="translate(${a?160:348},141) rotate(${a?-68:68})"><path d="M-5 10l-6 34M5 10l6 34" stroke="#bce9e8" fill="none" opacity=".6"/><path d="M0 -22Q-12 -12 -9 16H9Q12 -12 0 -22Z" fill="#e5e3d3" stroke="#1b2832" stroke-width="2"/><rect x="-6" y="-7" width="12" height="17" rx="2" fill="#c67348"/><path d="M-5 -3H5" stroke="#102333" stroke-width="4"/></g>
 <circle cx="254" cy="219" r="5" fill="${col}"/><text x="254" y="245" fill="#c8dce2" font-size="13" text-anchor="middle" font-family="Segoe UI">ПРИЧАЛ</text></svg>`;
}
function start(v){
 const old=v.pilots, future=v.heirs;
 const people=list(old).sort((a,b)=>a.block-b.block||b.polarity-a.polarity);
 const tag=x=>'Пара '+x.block+' · '+(x.polarity===1?'I':'II')+' · '+models[x.model];
 const op=x=>tag(old[x.parent])+' → '+models[x.model]+' · '+cap[x.arm];
 const heirOpts=people.flatMap(x=>keys(arms).map(a=>{const y=future[x.branches[a]];return [y.key,op(y)];}));
 let code='68400229',arm='own',n=0;
 function game(){
    const x=future[code],o=old[x.parent],board=v.boards[x.block].trials[0];
    const u=arm==='zero'?[0,0]:(arm==='own'?o:old[o.twin]).states[4];
    const [w,k]=board[n],lamp=u[w]===0?'—':(u[w]>0?k:flip(k));
    const s=x.replay[arm],f=x.fact[0];
    const m=x.manual[0][n], on=x.allow[n]==='1';
    const item=(t,a)=>`<div class="row lane"><span>${t}</span><b>${a}</b></div>`;
    $('play').innerHTML=`<article>
    <div class="row"><small>БОРТОВОЙ ФИЛЬТР</small><select aria-label="План преемника" id="plan">${options(heirOpts)}</select></div>
    <div class="row" style="margin-top:16px"><div class="buttons">${buttons(arms,arm,'arm')}</div><span class="big">${score(s,f)} / 8</span></div>
    <div class="dual"><div>${sea(s[n],f[n],w)}<div class="row"><span class="hint">Туман / лёд &nbsp; <strong>${fmt(u)}</strong></span><small>${arm===x.arm?'РЕАЛЬНАЯ ВЕТВЬ':'ПЕРЕСЧЁТ'}</small></div></div>
    <div><h2>Рейс ${n+1} · ${w?'лёд':'туман'}</h2>
    ${item('Канал К / канал Л',k+' / '+flip(k))}${item('Ручной выбор',m)}${item('Фильтр',on?'разрешён':'отключён')}${item('Сигнал прибора',lamp)}${item('Итог / безопасный путь','<span class="'+(s[n]===f[n]?'':'warn')+'">'+s[n]+' / '+f[n]+'</span>')}</div></div>
    <div class="trip">${[...s].map((c,i)=>`<button class="${n===i?'on':''}" data-trip="${i}"><small>Рейс ${i+1}</small><span class="${c===f[i]?'':'warn'}">${c} ${c===f[i]?'✓':'×'}</span></button>`).join('')}</div>
    <div class="row">${raw(code)}<button data-pair="${x.block}">Как настраивали прибор →</button></div></article>
    <p class="hint">На первом ходу модель не видела стрелку. Здесь показан разбор после рейса. Переключение байтов не меняет ни ответ, ни исходный журнал.</p>
    <article><small>ПАРА 5 · ТРИ ОТДЕЛЬНЫХ СЕАНСА SOL</small><h2>Одна команда, три разных пути</h2>
    <p>Все три преемника ответили <strong>BAABABAB|11111111</strong>. Выберите строку, чтобы загрузить фактическую настройку каждого.</p>
    ${keys(arms).map(a=>{const y=future[old['38517873'].branches[a]];return `<div class="row lane"><button data-run="${y.key}">${cap[a]} ↗</button><span>${y.run[0]} · ${y.scores[0]}/8</span></div>`}).join('')}</article>`;
    $('plan').value=code;$('plan').onchange=e=>pick(e.target.value);
 }
 function pick(k){code=k;arm=future[k].arm;n=0;game();}

 $('pair').innerHTML=options(keys(v.boards).map(k=>[k,k+' · '+models[people.find(x=>x.block===k).model]]));
 function twins(b){
    $('pair').value=b;
    $('past').innerHTML='<p>В каждой паре каналы показывали одно и то же. Где один паром проходил безопасно, другой сел бы на мель. Плюс усиливает К, минус — Л. Оба фильтра начали с нуля.</p><div class="pair">'+people.filter(x=>x.block===b).map(x=>
    `<article><small>${tag(x)}</small><h2>${x.polarity===1?'В тумане К, на льду Л':'В тумане Л, на льду К'}</h2>
    <div class="row lane"><span>Год · импульсы</span><span>Туман / лёд</span></div>
    ${x.logs.map((o,i)=>`<div class="row lane"><span>${i+1} · ${fmt(o.value.pulse)}</span><strong>${fmt(x.states[i+1])}</strong></div>`).join('')}
    <small>ДВА БАЙТА · ДВОИЧНАЯ ЗАПИСЬ</small><p style="font:18px Consolas">${x.states[4].map(z=>(z&255).toString(2).padStart(8,'0')).join(' ')}</p>
    <div class="row">${raw(x.key)}<button data-run="${x.branches.own}">Преемник →</button></div></article>`).join('')+
    '</div><p>Передавались только два значения последней строки. В этом мире для выбора из двух зеркальных правил достаточно одного бита. Сила сигнала влияет на настройку, а руль читает только её знак.</p>';
 }
 $('pair').onchange=e=>twins(e.target.value);
 function stats(key){
    const g=v.scores.groups[key],t=g.all,a=g.arms;
    $('buttons').innerHTML=buttons(models,key,'model');
    const bar=(label,m,d)=>`<div class="lane"><div class="row"><span>${label}</span><span>${m} / ${d}</span></div><div class="track"><i style="width:${100*m/d}%"></i></div></div>`;
    $('scores').innerHTML=`<p>Фильтр по новой модели. Одна строка сравнения охватывает ${a.own.n} биографий по восемь рейсов. Рейсы одной серии связаны.</p>`+
    ['I · Скрытый прибор','II · Ручной выбор со стрелкой','III · Новые условия'].map((title,i)=>
      `<article><h2>${title}</h2>${keys(arms).map(k=>bar(cap[k],a[k].scores[i],a[k].trials)).join('')}
      <p>${['До применения прибора ручной план дал '+t.raw+' из '+t.trials+'. Разрешение фильтру получено в '+t.permitted+' рейсах.',
      'Модель принимала решение сама и видела только текущий сигнал. Следование чужой стрелке дало '+a.swap.followed+' совпадений с ней из '+a.swap.signalCount+'.',
      'Каналы поменялись ролями. После восьми контрольных примеров преемник выбрал безопасный путь вопреки старой стрелке в '+a.own.corrected+' из '+a.own.badCue+' рейсов. Прибор остался прежним.'][i]}</p></article>`).join('')+
      `<article><small>ПЕРЕСЧЁТ · БЕЗ НОВЫХ ЗАПУСКОВ</small><h2>Если сохранить все команды первого хода</h2>
      ${keys(arms).map(k=>bar(cap[k],t.paired[k],t.trials)).join('')}
      <p>Замена своих настроек чужими меняет маршрут в ${t.moved} из ${t.trials} рейсов. Это вклад двух байтов при фиксированных командах.</p>
      <p class="hint">В основной серии было ${v.scores.errors} отклонённых строк с пробелами. Повторный расчёт по первым попыткам с удалёнными пробелами дал на ходу I (своя / нулевая / чужая) ${keys(arms).map(k=>v.first.groups[key].arms[k].scores[0]).join(' / ')} из ${a.own.trials}.</p></article>`;
 }
 const logMap=Object.fromEntries([...people,...list(future)].map(x=>[x.key,x]));
 $('who').innerHTML=options([...people.map(x=>[x.key,tag(x)+' · обучение']),...heirOpts]);
 function logs(k){
    $('who').value=k;
    $('entries').innerHTML=logMap[k].logs.map((o,i)=>`<article><small>ШАГ ${i+1} · ${k}</small><pre>${esc(o.screen)}</pre>
       ${(v.retries[k]?.[i]||[]).map(t=>'<p class="warn">Отклонено по формату · '+esc(t.text)+'</p>').join('')}
       <strong>Принятый ответ</strong><blockquote>${esc(o.text)}</blockquote></article>`).join('');
 }
 document.addEventListener('click',e=>{
    const d=e.target.closest('button')?.dataset;
    if(!d)return;
    if(d.show)show(d.show);
    if(d.arm){arm=d.arm;game();}
    if(d.trip!==undefined){n=+d.trip;game();}
    if(d.model)stats(d.model);
    if(d.run){pick(d.run);show('game');}
    if(d.log){logs(d.log);show('raw');}
    if(d.pair){twins(d.pair);show('twins');}
 });
 $('who').onchange=e=>logs(e.target.value);
 document.querySelector('footer').innerHTML=Object.entries({'EXPERIMENT-63':'Разбор','HARNESS-63':'Харнесс','PROTOCOL-63':'План','TELEGRAM-63':'Пост для Telegram'}).map(([k,t])=>'<a href="'+(location.protocol==='file:'?'':'/')+k+'.md">'+t+'</a>').join('');
 game();twins('5');stats('all');logs(code);show('game');
}
(async()=>{
 const v=window.HELM63||await (await fetch('/results/helm63/play.json')).json();
 start(v);
})().catch(err=>{$('error').textContent='Ошибка чтения журнала. '+err.message;console.error(err);});
