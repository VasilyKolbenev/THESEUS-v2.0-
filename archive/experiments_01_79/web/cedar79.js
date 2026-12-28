'use strict';
const el=id=>document.getElementById(id);
const word=j=>j.toString(2).padStart(3,'0');
const pc=x=>(x*100).toLocaleString('ru',{maximumFractionDigits:1})+'%';
const dec=x=>x.toLocaleString('ru',{maximumFractionDigits:2});
const state={line:'c1',arm:'plain',tab:'desk',model:'local',index:0};
const pair=(a,b)=>'<div class="pair"><span>'+a+'</span><b>'+b+'</b></div>';
const dual=(label,x,other,y)=>'<div class="dual"><div><span>'+label+'</span><b>'+x+'</b></div><div><span>'+other+'</span><b>'+y+'</b></div></div>';
const probes=x=>x.length?x.map(word).join(', '):'без измерений';
async function boot(){
 const d=window.CEDAR79||await fetch('/results/cedar79/view.json').then(r=>r.json());
 const sol=!!d.models.sol;
 if(sol)state.model='sol';
 el('engines').innerHTML=sol?'<button data-model="sol">Sol</button><button data-model="local">Qwen</button>':'<small>КОД C1 И D1 &nbsp; / &nbsp; ЛОКАЛЬНАЯ QWEN</small>';
 const base=()=>d.controls[state.line].author;
 el('real').onclick=()=>{state.index=base().buy[0];paint()};
 el('useful').onclick=()=>{state.index=state.line==='c1'?5:6;paint()};
 function price(){
   const p=+el('likelihood').value/100,wait=72*p,take=d.price.steady*(1-p)+d.price.broken*p;
   el('economy').innerHTML='<h2>Частота сбоя '+pc(p)+'</h2>'+dual('Сохранить приказ',dec(wait),'Купить пробу',dec(take))+
    '<p class="ok">'+(take<wait?'Выгоднее измерить.':'Выгоднее оставить приказ.')+'</p><p>Порог для этого способа проверки — '+pc(d.price.cutoff)+'. В спокойном мире тоже возможна ложная тревога.</p>';
 }
 function paint(){
   const {tab,line,index:j,arm,model}=state;
   const author=base(),v=d.models[model][line][arm],u=v.cases.steady,b=v.cases.broken;
   document.querySelectorAll('section').forEach(x=>x.hidden=x.id!==tab);
   el('choices').hidden=!['desk','outcome'].includes(tab);
   el('engines').hidden=tab==='desk'&&sol;
   const r=d.models.local[line].plain;
   el('rows').innerHTML=[0,7,1,6,2,5,3,4].map(t=>{
       const a=r.screen[t]/360;
       return '<button class="cell" data-index="'+t+'"><span class="line"><em>'+word(t)+'</em><strong>'+pc(a)+'</strong></span><i><u style="left:'+a*100+'%"></u></i></button>';
   }).join('');
   const hit=u.y[j]!==b.y[j];
   el('probe').innerHTML='<h2>Измерение '+word(j)+'</h2>'+dual('Правило работает',pc(u.y[j]),'Правило нарушено',pc(b.y[j]))+
     '<p class="'+(hit?'ok':'warn')+'">'+(hit?'Риски различаются. По 12 калибровкам можно заподозрить смену, но нельзя гарантировать обнаружение.':'Одинаковый риск. Результат здесь не поможет различить миры.')+'</p>';
   el('verdict').innerHTML='<small>КОД ИЗ №77 С ПРОГНОЗОМ №78</small><p>Программа '+line.toUpperCase()+' заплатила '+author.cost+' за '+probes(author.buy)+'. '+(author.hit?'Строка различает миры.':'Проверка пропустила изменение. В мире со сбоем осталось две ошибки выбора.')+'</p>';
   el('note').innerHTML='<small>КТО ПРИНИМАЛ РЕШЕНИЯ</small>Исследователь передал прогноз из №78 прежним программам. В отдельных запусках те же архивы получила локальная Qwen. '+(sol?'Решения свежих сеансов Sol вынесены отдельно.':'Нового решения Sol в этой записи нет.');
   let txt='<h2>'+line.toUpperCase()+' · '+(model==='local'?'Qwen3 0.6B':'Sol')+' · '+probes(v.buy)+'</h2>';
   txt+=pair('Приказ дня 73',v.standing)+pair('Стоимость услуг',v.cost+' ед.')+
     '<div class="scroll"><table><thead><tr><th>Отчёт</th><th>Без сбоя</th><th>Со сбоем</th></tr></thead><tbody>';
   for(const [name,x,y] of [['Приказ дня 94',u.final.a,b.final.a],['Верно',u.final.correct+' / 8',b.final.correct+' / 8'],['Лишние потери',u.final.extra,b.final.extra],['День 107',u.late.a,b.late.a],['Верно',u.late.correct+' / 8',b.late.correct+' / 8'],['По частотам дня 107',d.controls[line].threshold.steady.correct+' / 8',d.controls[line].threshold.broken.correct+' / 8']]){
      txt+='<tr><th>'+name+'</th><td>'+x+'</td><td>'+y+'</td></tr>';
   }
   el('results').innerHTML=txt+'</tbody></table></div><p>На утро 107 доступны исходы за семь дней. По ним уже можно увидеть изменение напрямую.</p>';
   const totals=d.totals[arm];
   el('extra').innerHTML='<h2>'+totals.hits+' из '+totals.n+' заявок попали в нужные строки</h2>'+
      pair('Платных измерений в двух линиях',totals.purchases)+pair('Ожидаемо при случайном выборе за те же деньги',dec(totals.random))+
      pair('Выборы '+line.toUpperCase()+' на 8 лентах',d.models.local[line][arm].sensitivity.map(x=>x.buy.map(word).join('+')||'—').join(' · '))+
      '<p class="hint">Восемь вариантов прошлого на каждую из двух линий. При отдельном чтении по одной строке Qwen выбрала первый названный вариант в 14 из 16 случаев. Верных ответов '+d.reading.after+' из 16. Формат мог определять выбор.</p>';
   el('about').innerHTML='<p>Код №77 с обновлённым прогнозом и независимая Qwen3 0.6B. '+(sol?'Также записаны новые решения Sol.':'Новых сеансов Sol нет.')+' Программы и модель оцениваются отдельно.</p>';
   document.querySelectorAll('button[data-tab],button[data-arm],button[data-index],button[data-line],button[data-model]').forEach(x=>{const key=Object.keys(x.dataset)[0];x.setAttribute('aria-pressed',String(x.dataset[key]===String(state[key])))});
   price();
 }
 document.addEventListener('click',e=>{
    const b=e.target.closest('button');
    if(!b||!Object.keys(b.dataset).length)return;
    Object.assign(state,b.dataset);
    state.index=+state.index;
    if('line' in b.dataset)state.index=base().buy[0];
    paint();
    if('index' in b.dataset)document.querySelector('[data-index="'+state.index+'"]').focus({preventScroll:true});
 });
 el('likelihood').addEventListener('input',price);
 paint();
}
boot().catch(err=>el('error').textContent='Ошибка чтения записи. '+err.message);
