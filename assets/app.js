(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var LANG=window.LANG||document.documentElement.lang||'es',ES=LANG==='es';
var esc=function(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var norm=function(s){return String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')};

/* menú */
var burger=$('.burger'),menu=$('#menu'),mbtn=$('.mbtn'),mega=$('#mega');
if(burger&&menu){burger.addEventListener('click',function(){var o=menu.classList.toggle('open');burger.setAttribute('aria-expanded',o)})}
if(mbtn&&mega){mbtn.addEventListener('click',function(e){e.stopPropagation();var o=mega.classList.toggle('open');mbtn.setAttribute('aria-expanded',o)});
 document.addEventListener('click',function(e){if(!mega.contains(e.target)&&e.target!==mbtn&&window.innerWidth>900){mega.classList.remove('open');mbtn.setAttribute('aria-expanded','false')}});
 document.addEventListener('keydown',function(e){if(e.key==='Escape'){mega.classList.remove('open');mbtn.setAttribute('aria-expanded','false')}})}

/* índice lateral activo */
var tocLinks=$$('.toc a');
if(tocLinks.length&&'IntersectionObserver' in window){var map={};tocLinks.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
 var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){tocLinks.forEach(function(a){a.classList.remove('on')});var a=map[en.target.id];if(a)a.classList.add('on')}})},{rootMargin:'-20% 0px -70% 0px'});
 Object.keys(map).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el)})}

/* actividades (home) */
if(window.ACTS&&$('#actpanel')){var acts=window.ACTS;var show=function(i){var a=acts[i];$('#actpanel').innerHTML='<div><p class="eyebrow">'+(ES?'Actividad del equipo':'Team practice')+'</p><h3>'+esc(a.t)+'</h3><p>'+esc(a.d)+'</p></div><ol>'+a.s.map(function(s){return '<li>'+esc(s)+'</li>'}).join('')+'</ol>';
 $$('#acts button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.act==i)})};
 $$('#acts button').forEach(function(b){b.addEventListener('click',function(){show(+b.dataset.act)})});show(0)}

/* filtro de temas */
var tq=$('#tq'),ta=$('#ta');
if(tq&&ta){var run=function(){var q=norm(tq.value.trim()),area=ta.value,n=0;
 $$('#catalog .acard').forEach(function(card){var okA=!area||card.dataset.area===area,vis=0;
  $$('li',card).forEach(function(li){var ok=okA&&(!q||norm(li.dataset.q+' '+li.textContent).indexOf(q)>-1);li.classList.toggle('hide',!ok);if(ok)vis++});
  card.classList.toggle('hide',!vis);n+=vis});
 $('#tcount').textContent=n+(ES?' fichas':' topics');$('#tempty').classList.toggle('hide',n>0)};
 var p=new URLSearchParams(location.search);if(p.get('q'))tq.value=p.get('q');if(p.get('area'))ta.value=p.get('area');
 tq.addEventListener('input',run);ta.addEventListener('change',run);run()}

/* filtro de guías */
var gq=$('#gq'),ga=$('#ga');
if(gq&&ga){var grun=function(){var q=norm(gq.value.trim()),a=ga.value;$$('.gsec').forEach(function(s){var v=0;var okA=!a||s.dataset.area===a;
 $$('.gcard',s).forEach(function(c){var ok=okA&&(!q||norm(c.textContent).indexOf(q)>-1);c.classList.toggle('hide',!ok);if(ok)v++});s.classList.toggle('hide',!v)})};
 gq.addEventListener('input',grun);ga.addEventListener('change',grun)}

/* filtro de fuentes */
var sq=$('#sq');if(sq){sq.addEventListener('input',function(){var q=norm(sq.value);$$('#srclist li').forEach(function(li){li.classList.toggle('hide',q&&norm(li.textContent).indexOf(q)<0)})})}

/* blog por categoría */
$$('#bcats button').forEach(function(b){b.addEventListener('click',function(){var c=b.dataset.cat;$$('#bcats button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
 $$('#bposts .post').forEach(function(p){p.classList.toggle('hide',c&&p.dataset.cat!==c)})})});

/* preparar la visita */
var pr=$('[data-print]');if(pr)pr.addEventListener('click',function(){window.print()});
var cl=$('[data-clear]');if(cl)cl.addEventListener('click',function(){$$('.checklist input').forEach(function(i){i.checked=false})});

/* mejora */
if(window.MEJORA&&$('#mj')){var M=window.MEJORA,sel=$('#mj');var mshow=function(){var m=M[+sel.value];
 $('#mjout').innerHTML='<h3>'+esc(m.t)+'</h3><p>'+esc(m.problema)+'</p><dl><dt>'+(ES?'Acciones propuestas':'Suggested actions')+'</dt><dd><ul>'+m.acciones.map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ul></dd><dt>'+(ES?'Cómo medir el cambio':'How to measure change')+'</dt><dd><ul>'+m.medir.map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ul></dd></dl>'};
 sel.addEventListener('change',mshow);mshow()}

/* cuestionario */
if(window.QUIZ&&$('#quiz')){var Q=window.QUIZ,box=$('#quiz'),set=[],i=0,score=0;
 var shuffle=function(a){a=a.slice();for(var k=a.length-1;k>0;k--){var j=Math.floor(Math.random()*(k+1));var t=a[k];a[k]=a[j];a[j]=t}return a};
 var start=function(){var area=$('#qa').value,n=+$('#qn').value;set=shuffle(Q.filter(function(q){return !area||q.a===area}));if(n)set=set.slice(0,n);i=0;score=0;draw()};
 var draw=function(){if(i>=set.length){box.innerHTML='<p class="eyebrow">'+(ES?'Resultado':'Result')+'</p><h2>'+score+' / '+set.length+'</h2><p>'+(score/set.length>=.8?(ES?'Muy bien: dominas los principios de la atención primaria.':'Well done: you know the principles of primary care.'):(ES?'Revisa las explicaciones y las fichas relacionadas para seguir aprendiendo.':'Review the explanations and related topics to keep learning.'))+'</p><button class="btn primary" type="button" id="qagain">'+(ES?'Repetir':'Try again')+'</button>';$('#qagain').onclick=start;return}
  var q=set[i];var area=window.AREAS&&window.AREAS[q.a]||'';
  box.innerHTML='<p class="qprog">'+(ES?'Pregunta ':'Question ')+(i+1)+' / '+set.length+(area?' · '+esc(area):'')+'</p><div class="bar"><i style="width:'+Math.round(i/set.length*100)+'%"></i></div><h2>'+esc(q.q)+'</h2><div class="answers">'+q.o.map(function(o,k){return '<button type="button" class="answer" data-k="'+k+'">'+esc(o)+'</button>'}).join('')+'</div><div id="qfb"></div>';
  $$('.answer',box).forEach(function(b){b.addEventListener('click',function(){var k=+b.dataset.k;var ok=k===q.k;if(ok)score++;
   $$('.answer',box).forEach(function(x){x.disabled=true;if(+x.dataset.k===q.k)x.classList.add('correct')});if(!ok)b.classList.add('wrong');
   $('#qfb').innerHTML='<p class="feedback"><strong>'+(ok?(ES?'Correcto. ':'Correct. '):(ES?'No exactamente. ':'Not quite. '))+'</strong>'+esc(q.e)+'</p><button class="btn primary" type="button" id="qnext">'+(i+1<set.length?(ES?'Siguiente':'Next'):(ES?'Ver resultado':'See result'))+'</button>';
   $('#qnext').onclick=function(){i++;draw();box.scrollIntoView({block:'nearest'})};$('#qnext').focus()})})};
 $('#qstart').addEventListener('click',start);var p2=new URLSearchParams(location.search);if(p2.get('area'))$('#qa').value=p2.get('area');start()}

/* buscador */
var qi=$('#q');if(qi&&$('#results')){var IDX=null,res=$('#results'),cnt=$('#qcount');
 var hl=function(t,ws){var s=esc(t);ws.forEach(function(w){if(w.length>2){try{s=s.replace(new RegExp('('+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','ig'),'<mark>$1</mark>')}catch(e){}}});return s};
 var search=function(){if(!IDX)return;var q=norm(qi.value.trim());var ws=q.split(/\s+/).filter(Boolean);if(!ws.length){res.innerHTML='';cnt.textContent='';return}
  var out=[];IDX.forEach(function(d){var t=norm(d.t),s=norm(d.s+' '+d.k+' '+d.x),sc=0,all=true;ws.forEach(function(w){var a=t.indexOf(w)>-1,b=s.indexOf(w)>-1;if(!a&&!b)all=false;sc+=(a?10:0)+(b?2:0)});if(all&&sc)out.push([sc+(t.indexOf(q)===0?20:0),d])});
  out.sort(function(a,b){return b[0]-a[0]});cnt.textContent=out.length+(ES?' resultados':' results');
  res.innerHTML=out.slice(0,60).map(function(o){var d=o[1];return '<li><span class="tag">'+esc(d.k)+'</span><br><a href="'+d.u+'">'+hl(d.t,ws)+'</a>'+(d.s?'<p>'+hl(d.s,ws)+'</p>':'')+'</li>'}).join('')||'<li>'+(ES?'Sin resultados. Prueba con otra palabra.':'No results. Try another word.')+'</li>';
  history.replaceState(null,'','?q='+encodeURIComponent(qi.value))};
 fetch('/assets/search-'+LANG+'.json').then(function(r){return r.json()}).then(function(j){IDX=j;var p=new URLSearchParams(location.search);if(p.get('q'))qi.value=p.get('q');search()});
 qi.addEventListener('input',search)}
})();
