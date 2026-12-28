'use strict';
const $=id=>document.getElementById(id);
const fmt=(x,n=3)=>x.toFixed(n).replace('.',',');
const stamp=t=>t===null?'Без запроса':'t = '+fmt(t);
const card=(label,x,desc,kind='')=>`<div class="stat ${kind}"><small>${label}</small><div class="stamp">${x}</div><span>${desc}</span></div>`;
function run(data){
 const D=data.deadline, cut=data.intervention, C=data.price;
 let pos=D, frame=0, started=0;
 function stop(){
   cancelAnimationFrame(frame);frame=0;$('play').textContent='▶ Проиграть паузу';
 }
 function monitor(q,blank,flip){
   let r=blank?0:1,u=0,t=0;
   const ticks=Array.from({length:32},(_,i)=>(i+1)*D/32).concat(cut).sort((a,b)=>a-b);
   for(const until of ticks){
     const next=dt=>u*Math.exp(-dt/2)+4*r*(Math.exp(-dt/8)-Math.exp(-dt/2))/3;
     const dt=until-t;
     if(q*next(dt)>=C){
       let lo=0,hi=dt;
       for(let i=0;i<43;i++){
         const mid=(lo+hi)/2;
         if(q*next(mid)<C)lo=mid;else hi=mid;
       }
       return t+hi;
     }
     u=next(dt);r*=Math.exp(-dt/8);t=until;
     if(t===cut&&flip)q=1-q;
   }
   return null;
 }
 const state=()=>{
   const r=data.lookup[+$('k').value], blank=$('blank').checked, flip=$('flip').checked;
   const hit=monitor(r.q,blank,flip), replay=blank?null:(flip?r.edited:r.time);
   if((hit===null)!==(replay===null)||Math.abs(hit-replay)>1e-8)throw Error('Replay mismatch');
   return {q:r.q,k:r.k,blank,flip,hit,replay,old:blank?null:r.time};
 };
 function chart(){
   const w=$('plot').clientWidth,h=$('plot').clientHeight;
   if(!w)return;
   const {q,blank,flip,hit}=state();
   const X=t=>36+(w-49)*t/D,Y=y=>15+(h-40)*(1-y/.66);
   const p=(t,f)=>blank?0:f*4*(Math.exp(-t/8)-Math.exp(-t/2))/3;
   const line=(t1,v1,t2,v2,c,d='')=>`<path d="M${X(t1)},${Y(v1)}L${X(t2)},${Y(v2)}" fill="none" stroke="${c}" stroke-dasharray="${d}"/>`;
   const label=(x,y,s,a='middle',c='#9bafb9')=>`<text x="${x}" y="${y}" fill="${c}" text-anchor="${a}" font-family="Consolas,monospace" font-size="12">${s}</text>`;
   const mint='#75e3c2',orange='#ffbf78';
   let s='';
   for(const v of [0,.2,.4,.6])s+=line(0,v,D,v,'#2c404a')+label(29,Y(v)+4,fmt(v,1),'end');
   for(const t of [0,1,2,3,D])s+=label(X(t),h-4,t===D?'D':t);
   s+=line(0,C,D,C,'#b1bfcb','5 4');
   const path=(a,b,f,c,dotted=false)=>{
     const pts=Array.from({length:121},(_,i)=>a+(b-a)*i/120);
     return `<polyline points="${pts.map(t=>X(t)+','+Y(p(t,f))).join(' ')}" fill="none" stroke-width="${dotted?1.5:2.8}" stroke="${c}" stroke-dasharray="${dotted?'3 5':'none'}" stroke-linecap="round"/>`;
   };
   s+=path(0,pos,q,mint,flip);
   if(flip){
     s+=line(cut,0,cut,.65,'#bf9566','3 5')+label(X(cut)+5,Y(.63),'правка','start',orange);
     s+=path(0,Math.min(pos,cut),q,mint);
     if(pos>=cut)s+=line(cut,p(cut,q),cut,p(cut,1-q),orange)+path(cut,pos,1-q,orange);
   }
   if(hit!==null && pos>=hit){
     const x=X(hit);
     s+=line(hit,0,hit,C,'#c7ddd5','3 4')+`<circle cx="${x}" cy="${Y(C)}" r="5" fill="#fffdf3"/>`+
       label(x+5,Y(C)-12,fmt(hit,2),'start','#fffdf3');
   }
   const end=flip&&pos>=cut;
   s+=`<circle cx="${X(pos)}" cy="${Y(p(pos,end?1-q:q))}" r="4" fill="${end?orange:mint}"/>`;
   $('plot').innerHTML=`<svg role="img" aria-label="Сигнал до срока 3,697. ${stamp(hit)}">${s}</svg>`;
   $('signal').textContent='t = '+fmt(pos,2)+'  ·  '+(hit!==null&&pos>=hit?'Запрос выдан':pos<D?'Пауза продолжается':'Срок истёк без проверки');
 }
 function refresh(){
   stop();pos=D;
   const {k,q,blank,flip,hit,replay,old}=state();
   $('kk').textContent=k;$('q').textContent='q = '+fmt(q);
   $('info').textContent=blank?'Без следа r и u остаются нулевыми.':flip?'Риск меняется с '+fmt(q)+' до '+fmt(1-q)+'. Пунктиром показан прежний ход.':'Риск равен (k + 1) / 18. Порог достижим при 10 ошибках и более.';
   $('duo').innerHTML=card('По ходу времени',stamp(hit),'Слежение за состоянием')+card('Спящий двойник',stamp(replay),'Пересчёт по полной записи')+card('Первоначальный таймер',stamp(old),'Без сведений о правке',old===replay?'dim':'hot');
   $('verdict').textContent=blank?'Здесь мы не внесли начальное расхождение. Активность из пустоты не возникает.':old!==replay?'Правка меняет решение. По полной записи двойник повторяет его, а прежнее расписание уже не подходит.':'Оба способа дают один ответ. По этому эпизоду невозможно определить, выполнялись ли вычисления во время паузы.';
   chart();
 }
 $('play').onclick=()=>{
   if(frame){stop();$('play').textContent='▶ Продолжить';return}
   if(pos>=D)pos=0;
   started=performance.now()-pos*1200;
   $('play').textContent='Ⅱ Пауза';
   function tick(t){pos=Math.min(D,Math.max(0,(t-started)/1200));chart();if(pos>=D)stop();else frame=requestAnimationFrame(tick)}
   frame=requestAnimationFrame(tick);
 };
 for(const name of ['k','blank','flip'])$(name).oninput=refresh;
 $('reset').onclick=()=>{$('k').value=13;$('blank').checked=$('flip').checked=false;refresh()};
 new ResizeObserver(chart).observe($('plot'));
 function metrics(key){
   const a=data[key],s=a.results,delta=100*(s.flow.loss/s.public.loss-1);
   $('stable').classList.toggle('selected',key==='S');$('reverse').classList.toggle('selected',key==='R');
   $('metric').innerHTML=card('Потери относительно публичного', (delta>0?'+':'')+fmt(delta,1)+' %',key==='S'?'Прошлая частота сохранилась':'Риски 0,2 и 0,8 поменялись местами',delta>0?'hot':'')+
    card('Решение поменялось',a.check.switches+' / '+a.n,'После подмены оценки риска')+
    card('Расхождения с двойником',a.check.replay+' / '+a.n,'При доступе к правке');
   $('counts').innerHTML=Object.entries(s).map(([m,r])=>`<tr><td>${data.labels[m]}</td><td>${fmt(r.brier,4)}</td><td>${fmt(r.loss,4)}</td><td>${r.buy}</td><td>${r.false}</td><td>${r.miss}</td></tr>`).join('');
 }
 $('stable').onclick=()=>metrics('S');$('reverse').onclick=()=>metrics('R');
 const qs=[
 ['Что продолжает действовать в паузе?','Изменяем только внутренний след при том же видимом входе. Проверяем, повторит ли вычисление по записи время и содержание события.','Двойник справился во всех 4 096 эпизодах.'],
 ['Знает ли система, когда ошибётся именно она?','Прогноз фиксируется до исхода. Отключаем путь от оценки к действию. Соперник получает такой же доступ к данным.','В 0.1 достаточно таблицы. После смены частот доверие к прошлому вредит.'],
 ['Различает ли она себя и мир?','Показываем одинаковую историю при поломке собственного канала и изменении мира. Ждём различающей пробы и двух заранее разных прогнозов.','В №41 есть отдельный удачный пример. Строгий критерий тогда не выполнен.'],
 ['Кто получает доступ к обнаруженной ошибке?','Проверяем влияние одного сигнала на память, внимание и действие. Разрываем по одной связи и восстанавливаем её.','В прототипе есть только один выход.'],
 ['Появляется ли собственное намерение?','Возможность бездействовать, отсутствие просьбы исследовать себя. Проверяем возникновение вопроса, затратную пробу и возвращение к ней после паузы.','Запланировано для №42. В этой версии цель задана.'],
 ['Что сохраняется при изменении себя?','Меняем память и вычислитель по отдельности. Повторяем на незнакомой задаче с другой причиной ошибки.','В №38 переносилось предпочтение. Перенос нового способа проверки пока не установлен.']];
 $('matrix').innerHTML=qs.map(([t,p,r],i)=>`<details ${i===0?'open':''}><summary><b>0${i+1}</b>${t}</summary><p>${p}<br><em>${r}</em></p></details>`).join('');
 for(const b of document.querySelectorAll('nav button'))b.onclick=()=>{
   stop();for(const a of document.querySelectorAll('nav button'))a.classList.toggle('selected',a===b);
   for(const a of document.querySelectorAll('section'))a.hidden=a.id!==b.dataset.page;
   chart();
 };
 metrics('S');refresh();
}
async function load(){
 try{run(window.FLOW4 || await (await fetch('/results/flow4/scores.json')).json())}
 catch(e){$('error').textContent='Не удалось прочитать результаты. Откройте автономный файл NOUS-4.html.';throw e}
}
load();
