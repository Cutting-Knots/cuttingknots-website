(function(){
  var root=document.documentElement;
  var EN=root.lang==='en';
  /* theme: header toggle and footer choice (auto / light / dark), remembered per viewer */
  function setTheme(v){if(v==='light'||v==='dark')root.setAttribute('data-theme',v);else root.removeAttribute('data-theme');
    try{v==='auto'?localStorage.removeItem('ck-theme'):localStorage.setItem('ck-theme',v)}catch(e){}
    document.querySelectorAll('[data-theme-set]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-theme-set')===(root.getAttribute('data-theme')||'auto')))})}
  document.querySelectorAll('[data-theme-toggle]').forEach(function(b){b.addEventListener('click',function(){
    var cur=root.getAttribute('data-theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');setTheme(cur==='dark'?'light':'dark')})});
  document.querySelectorAll('[data-theme-set]').forEach(function(b){b.addEventListener('click',function(){setTheme(b.getAttribute('data-theme-set'))})});
  setTheme(root.getAttribute('data-theme')||'auto');
  /* phone menu */
  var mb=document.getElementById('menu-btn'),sheet=document.getElementById('sheet');
  function setMenu(o){sheet.hidden=!o;mb.setAttribute('aria-expanded',String(o));mb.setAttribute('aria-label',o?(EN?'Close the menu':'Chiudi il menu'):(EN?'Open the menu':'Apri il menu'));document.body.style.overflow=o?'hidden':''}
  if(mb&&sheet){mb.addEventListener('click',function(){setMenu(sheet.hidden)});
  sheet.addEventListener('click',function(e){if(e.target.closest('a'))setMenu(false)});
  addEventListener('keydown',function(e){if(e.key==='Escape'&&!sheet.hidden){setMenu(false);mb.focus()}})}
  /* "Divisioni" panel in the header: opens on click or tap, closes on Escape, outside click or a link */
  document.querySelectorAll('.dd').forEach(function(dd){
    var b=dd.querySelector('.dd-btn'),p=dd.querySelector('.dd-panel');
    function set(o){p.hidden=!o;b.setAttribute('aria-expanded',String(o))}
    b.addEventListener('click',function(e){e.stopPropagation();set(p.hidden)});
    p.addEventListener('click',function(e){if(e.target.closest('a'))set(false)});
    dd.addEventListener('keydown',function(e){if(e.key==='Escape'&&!p.hidden){set(false);b.focus()}});
    dd.addEventListener('focusout',function(e){if(!dd.contains(e.relatedTarget))set(false)});
  });
  if(!window.__ckDdDoc){window.__ckDdDoc=true;document.addEventListener('click',function(e){document.querySelectorAll('.dd').forEach(function(dd){if(!dd.contains(e.target)){var p=dd.querySelector('.dd-panel');if(p&&!p.hidden){p.hidden=true;dd.querySelector('.dd-btn').setAttribute('aria-expanded','false')}}})})}
  /* copy the email address */
  document.querySelectorAll('[data-copy]').forEach(function(cb){
    var label=cb.textContent,cs=document.getElementById('copy-status'),txt=cb.getAttribute('data-copy');
    cb.addEventListener('click',function(){var done=function(t){cb.textContent=t;if(cs)cs.textContent=t;setTimeout(function(){cb.textContent=label;if(cs)cs.textContent=''},2200)};
      var sel=function(){var el=document.querySelector('.mail');if(!el)return;var r=document.createRange();r.selectNodeContents(el);var s=getSelection();s.removeAllRanges();s.addRange(r);done(EN?'Address selected':'Indirizzo selezionato')};
      try{navigator.clipboard.writeText(txt).then(function(){done(EN?'Copied':'Copiato')},sel)}catch(e){sel()}})});

  /* work cards: a silent preview plays on mouse hover or keyboard focus, and on touch screens while the card sits in the
     middle of the screen (one at a time). Nothing plays with reduced motion. */
  var RMV=matchMedia('(prefers-reduced-motion: reduce)');
  var wks=[].slice.call(document.querySelectorAll('.wk'));
  function wkPlay(c){var v=c.querySelector('video');if(!v||RMV.matches)return;
    if(!v.getAttribute('src')){v.src=v.getAttribute('data-src');v.addEventListener('playing',function(){if(c.__on)c.classList.add('vid-on')})}
    c.__on=true;if(!v.paused&&v.currentTime>0)c.classList.add('vid-on');var pr=v.play();if(pr&&pr.catch)pr.catch(function(){})}
  function wkStop(c){var v=c.querySelector('video');if(!v)return;c.__on=false;c.classList.remove('vid-on');v.pause();try{if(v.readyState)v.currentTime=0}catch(e){}}
  wks.forEach(function(c){if(!c.querySelector('video'))return;
    c.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse')wkPlay(c)});
    c.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse')wkStop(c)});
    c.addEventListener('focusin',function(){wkPlay(c)});
    c.addEventListener('focusout',function(){wkStop(c)})});
  if(wks.length&&!matchMedia('(hover: hover) and (pointer: fine)').matches&&'IntersectionObserver' in window){
    var cur=null,io=new IntersectionObserver(function(es){es.forEach(function(e){
      if(e.isIntersecting){if(cur&&cur!==e.target)wkStop(cur);cur=e.target;wkPlay(cur)}else if(e.target===cur){wkStop(cur);cur=null}})},{rootMargin:'-40% 0px -40% 0px'});
    wks.forEach(function(c){if(c.querySelector('video'))io.observe(c)})}
  /* detail page video: plays muted on arrival unless reduced motion is on (controls stay available) */
  document.querySelectorAll('video[data-autoplay]').forEach(function(v){if(!RMV.matches){var pr=v.play();if(pr&&pr.catch)pr.catch(function(){})}});
  /* Lavori filters: one choice at a time, by type or by topic */
  var fl=document.querySelector('.wk-filters');
  if(fl){fl.hidden=false;var cnt=document.getElementById('wk-count');
    fl.addEventListener('click',function(e){var b=e.target.closest('button[data-f]');if(!b)return;var f=b.getAttribute('data-f'),n=0;
      fl.querySelectorAll('button[data-f]').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});
      wks.forEach(function(c){var ok=f==='*'||(f.indexOf('type:')===0?c.getAttribute('data-type')===f.slice(5):f.indexOf('svc:')===0?(c.getAttribute('data-services')||'').split('|').indexOf(f.slice(4))>=0:(c.getAttribute('data-tags')||'').split('|').indexOf(f.slice(4))>=0);
        c.hidden=!ok;if(ok)n++;else wkStop(c)});
      if(cnt)cnt.textContent=n+(EN?(n===1?' item shown':' items shown'):(n===1?' lavoro mostrato':' lavori mostrati'))})}
  /* old links such as /prodotti#forma arrive here as /lavori#forma: open that work's page */
  if(fl&&location.hash.length>1){var hc=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(hc&&hc.classList.contains('wk')&&hc.querySelector('a'))location.replace(hc.querySelector('a').href)}

  /* visit statistics (Vercel Web Analytics, no cookies): CTA clicks and prepared emails */
  function ev(n,d){try{window.va&&window.va('event',{name:n,data:d||{}})}catch(e){}}
  document.addEventListener('click',function(e){var a=e.target.closest('a,button');if(!a)return;
    var h=a.getAttribute('href')||'';
    if(a.hasAttribute('data-ev'))ev(a.getAttribute('data-ev'),{page:location.pathname});
    else if(h.indexOf('mailto:')===0)ev('cta_email',{page:location.pathname});
    else if(a.closest('.wk'))ev('work_open',{id:a.closest('.wk').id});
    else if(a.classList.contains('cta-sm')||a.classList.contains('btn-accent'))ev('cta_contact',{page:location.pathname})});
  /* contact form: builds the email; nothing is sent by the site */
  var ct=document.getElementById('ct-form');
  if(ct){var pre=new URLSearchParams(location.search).get('s'),po=pre&&ct.service.querySelector('option[data-k="'+pre.replace(/[^a-z0-9-]/g,'')+'"]');if(po)po.selected=true;
    ct.addEventListener('submit',function(e){e.preventDefault();
    var err=document.getElementById('ct-err'),bad=null;
    ['name','company','message'].forEach(function(n){var f=ct[n],ok=!!f.value.trim();f.setAttribute('aria-invalid',String(!ok));if(!ok&&!bad)bad=f});
    var cs=ct.consent;cs.setAttribute('aria-invalid',String(!cs.checked));if(!cs.checked&&!bad)bad=cs;
    if(bad){err.textContent=EN?'Please fill in the highlighted fields and accept the privacy notice.':'Compilate i campi evidenziati e accettate l\'informativa privacy.';err.hidden=false;bad.focus();return}
    err.hidden=true;var to=ct.getAttribute('data-email'),svc=ct.service.value;
    var subj=svc+' – '+ct.company.value.trim();
    var lines=[(EN?'Name: ':'Nome: ')+ct.name.value.trim(),(EN?'Company: ':'Azienda: ')+ct.company.value.trim(),(EN?'Topic: ':'Argomento: ')+svc,'',ct.message.value.trim()];
    ev('contact_form',{service:svc});
    location.href='mailto:'+to+'?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(lines.join('\n'));
    var d=document.getElementById('ct-done');d.hidden=false;
    d.textContent=EN?'Your email app should open with the message ready: press Send. If nothing opens, write to '+to+'.':'Si dovrebbe aprire la vostra email con il messaggio pronto: premete Invia. Se non si apre nulla, scriveteci a '+to+'.'})}

  /* software request: builds the email from the form; nothing is sent by the site */
  var sw=document.getElementById('sw-form');
  if(sw){var q=new URLSearchParams(location.search).get('p');if(q&&sw.product.querySelector('option[value="'+q+'"]'))sw.product.value=q;
    var keyF=document.getElementById('sw-key-f');
    function mode(){var lic=sw.querySelector('input[name=mode]:checked').value==='licence';keyF.hidden=!lic;sw.key.required=lic}
    sw.addEventListener('change',function(e){if(e.target.name==='mode')mode()});mode();
    sw.addEventListener('submit',function(e){e.preventDefault();
      var err=document.getElementById('sw-err'),bad=null;
      ['name','company','key'].forEach(function(n){var f=sw[n],ok=!f.required||f.value.trim();f.setAttribute('aria-invalid',String(!ok));if(!ok&&!bad)bad=f});
      var cs=sw.consent;if(cs){cs.setAttribute('aria-invalid',String(!cs.checked));if(!cs.checked&&!bad)bad=cs}
      if(bad){err.textContent=EN?'Please fill in the highlighted fields and accept the privacy notice.':'Compilate i campi evidenziati e accettate l\'informativa privacy.';err.hidden=false;bad.focus();return}
      err.hidden=true;
      var lic=sw.querySelector('input[name=mode]:checked').value==='licence',prod=sw.product.options[sw.product.selectedIndex].text;
      var subj=(EN?'Software request: ':'Richiesta software: ')+prod+(lic?(EN?' (licence)':' (licenza)'):(EN?' (trial / info)':' (prova / informazioni)'));
      var lines=[(EN?'Product: ':'Prodotto: ')+prod,(EN?'Request: ':'Richiesta: ')+(lic?(EN?'I already have a licence':'Ho già una licenza'):(EN?"I'd like to try it or know more":'Vorrei provarlo o saperne di più'))];
      if(lic)lines.push((EN?'Licence key: ':'Codice di licenza: ')+sw.key.value.trim().toUpperCase());
      lines.push((EN?'Name: ':'Nome: ')+sw.name.value.trim(),(EN?'Company: ':'Azienda: ')+sw.company.value.trim());
      if(sw.notes.value.trim())lines.push('',(EN?'Notes: ':'Note: ')+sw.notes.value.trim());
      var to=sw.getAttribute('data-email');ev('software_request',{product:prod,licence:lic});
      location.href='mailto:'+to+'?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(lines.join('\n'));
      var d=document.getElementById('sw-done');d.hidden=false;
      d.textContent=EN?'Your email app should open with the request ready: press Send. If nothing opens, write to '+to+'.':'Si dovrebbe aprire la vostra email con la richiesta pronta: premete Invia. Se non si apre nulla, scriveteci a '+to+'.'})}

  /* the home scene: everything is driven by scroll position */
  if(!document.querySelector('.scene'))return;
  var scene=document.querySelector('.scene'),sym=document.getElementById('sym'),cutp=document.getElementById('cutp'),bar=document.getElementById('bar');
  var th=['t1','t2','t3'].map(function(i){return document.getElementById(i)}),tl=document.getElementById('tl'),hint=document.getElementById('hint');
  var P0=[19,246],N=[0.6563,0.7551],D=[0.7548,-0.6559],TIP=364.3,REACH=420;  /* the cut line, its normal and direction; TIP = far end of the bar along the cut */
  var clamp=function(v){return v<0?0:v>1?1:v},ease=function(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2};
  var RM=matchMedia('(prefers-reduced-motion: reduce)');
  function pt(a,s){return (P0[0]+D[0]*a+N[0]*s).toFixed(1)+','+(P0[1]+D[1]*a+N[1]*s).toFixed(1)}
  var ha=document.getElementById('ha'),hb=document.getElementById('hb');
  var out3=function(t){return 1-Math.pow(1-t,3)};
  function render(p){
    /* form 0–.24 · fast cut .27–.37 · halves kick apart and settle .33–.5 · threads .42–.62 */
    var form=out3(clamp(p/.24)),cut=out3(clamp((p-.27)/.10)),thr=clamp((p-.42)/.2);
    sym.style.setProperty('--draw',(1-form).toFixed(4));
    sym.style.setProperty('--fill',(.12+.88*clamp((form-.3)/.7)).toFixed(3));
    sym.style.setProperty('--olo',(1-clamp(cut*6)).toFixed(3));
    var b=REACH*(1-cut),tip=TIP-b;
    bar.setAttribute('transform','translate('+(-D[0]*b).toFixed(2)+','+(-D[1]*b).toFixed(2)+')');
    cutp.setAttribute('points',[pt(tip,-2000),pt(3000,-2000),pt(3000,2000),pt(tip,2000)].join(' '));
    var k=clamp((p-.33)/.17),g=7*Math.sin(Math.PI*k)*(1-k*.4);
    ha.setAttribute('transform','translate('+(-N[0]*g).toFixed(2)+','+(-N[1]*g).toFixed(2)+')');
    hb.setAttribute('transform','translate('+(N[0]*g).toFixed(2)+','+(N[1]*g).toFixed(2)+')');
    th.forEach(function(el,i){var v=clamp(thr*1.3-i*.1);el.style.strokeDashoffset=(100*(1-v)).toFixed(2);el.style.visibility=v>0?'visible':'hidden'});
    tl.style.setProperty('--labels',clamp((p-.56)/.08).toFixed(3));
    tl.style.pointerEvents=p>.6?'auto':'none';
    hint.style.setProperty('--hint',(1-clamp(p/.1)).toFixed(3));
  }
  var raf=0;
  function update(){raf=0;if(RM.matches){render(1);return}var r=scene.getBoundingClientRect(),total=scene.offsetHeight-innerHeight;render(total>0?clamp(-r.top/total):1)}
  addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(update)},{passive:true});
  addEventListener('resize',update);
  if(RM.addEventListener)RM.addEventListener('change',update);
  update();
})();
