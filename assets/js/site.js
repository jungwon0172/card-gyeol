/* 모든 페이지 공통: 광고 동의, 화면 설정, 용어 풀이, 비교함, 찜, 최근 본 카드 */
(function(){
var P='cardgyeol.',S={get:function(k,d){try{var v=localStorage.getItem(P+k);return v===null?d:JSON.parse(v)}catch(e){return d}},set:function(k,v){try{localStorage.setItem(P+k,JSON.stringify(v));return true}catch(e){return false}}};
var R=document.body.dataset.root||'',D=window.CG,html=document.documentElement,$=function(q,e){return(e||document).querySelector(q)},$$=function(q,e){return[].slice.call((e||document).querySelectorAll(q))};
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function won(n){return Math.round(n).toLocaleString('ko-KR')+'원'}
function toast(t){$$('.toast').forEach(function(x){x.remove()});var e=document.createElement('div');e.className='toast';e.setAttribute('role','status');e.textContent=t;document.body.appendChild(e);setTimeout(function(){e.remove()},2600)}
var by={};D.cards.forEach(function(c){by[c.id]=c});
/* 저장된 목록에서 지금 있는 카드만 씁니다 */
function list(k){var a=S.get(k,[]);return Array.isArray(a)?a.filter(function(i,n){return Object.prototype.hasOwnProperty.call(by,i)&&a.indexOf(i)===n}):[]}
/* ---- 광고와 쿠키 ---- */
var CK='cardgyeol_cookie_consent',consent=null;try{consent=localStorage.getItem(CK)}catch(e){}
if(consent&&consent!=='declined')consent='accepted';
function loadAds(){
  if(!('ads' in document.body.dataset)||consent==='declined'||$('#adsjs'))return;
  window.adsbygoogle=window.adsbygoogle||[];if(consent!=='accepted')window.adsbygoogle.requestNonPersonalizedAds=1;
  var s=document.createElement('script');s.id='adsjs';s.async=true;s.crossOrigin='anonymous';s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2557338953436433';document.head.appendChild(s);
}
function banner(){
  var e=document.createElement('div');e.id='cookieBanner';e.setAttribute('role','region');e.setAttribute('aria-label','쿠키 안내');
  e.innerHTML='<span>광고에 쿠키를 사용합니다. <a href="'+R+'privacy.html">자세히</a></span><button type="button" data-v="declined">거부</button><button type="button" data-v="accepted">동의</button>';
  document.body.appendChild(e);document.body.classList.add('has-cookie');
  e.addEventListener('click',function(x){var v=x.target.dataset.v;if(!v)return;try{localStorage.setItem(CK,v)}catch(_){}var had=$('#adsjs');consent=v;e.remove();document.body.classList.remove('has-cookie');if(v==='declined'&&had)location.reload();else loadAds()});
}
if(!consent)banner();loadAds();
var cr=$('#cookieReset');if(cr)cr.onclick=function(){try{localStorage.removeItem(CK)}catch(e){}location.reload()};
/* ---- 화면 ---- */
var bb=$('#bigBtn');$('#themeBtn').onclick=function(){var t=html.dataset.theme==='dark'?'light':'dark';html.dataset.theme=t;try{localStorage.setItem(P+'theme',t)}catch(e){}};
bb.setAttribute('aria-pressed',!!html.dataset.big);
bb.onclick=function(){if(html.dataset.big){delete html.dataset.big;try{localStorage.removeItem(P+'big')}catch(e){}}else{html.dataset.big=1;try{localStorage.setItem(P+'big','1')}catch(e){}}bb.setAttribute('aria-pressed',!!html.dataset.big)};
/* ---- 용어 풀이 ---- */
document.addEventListener('click',function(e){
  var g=e.target.closest('.gl'),old=$('#glpop');if(old)old.remove();if(!g||(old&&old.dataset.t===g.dataset.t))return;
  var p=document.createElement('span');p.id='glpop';p.dataset.t=g.dataset.t;p.setAttribute('role','status');p.innerHTML='<b>'+esc(g.dataset.t)+'</b> '+esc(D.gloss[g.dataset.t]);
  var host=g.closest('p,li,td,th,dt,dd')||g;if(host===g)g.after(p);else host.appendChild(p);
});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){var p=$('#glpop');if(p)p.remove()}});
/* ---- 비교함·찜 ---- */
function sync(){
  var c=list('compare'),s=list('saved'),m=list('mine');
  $$('[data-cmp]').forEach(function(b){var on=c.indexOf(b.dataset.cmp)>=0;b.setAttribute('aria-pressed',on);b.textContent=on?'비교함에 담음':'비교 담기'});
  $$('[data-save]').forEach(function(b){var on=s.indexOf(b.dataset.save)>=0;b.setAttribute('aria-pressed',on);b.textContent=on?'찜함':'찜'});
  $$('[data-mine]').forEach(function(b){var on=m.indexOf(b.dataset.mine)>=0;b.setAttribute('aria-pressed',on);b.textContent=on?'내 카드에 있음':'내 카드에 추가'});
  var t=$('#tray');if(t)t.remove();
  if(c.length&&!document.body.dataset.notray){t=document.createElement('div');t.id='tray';t.innerHTML='<span>비교 '+c.length+'장</span><a href="'+R+'compare.html">비교하기</a><button type="button">비우기</button>';document.body.appendChild(t);$('button',t).onclick=function(){S.set('compare',[]);sync()}}
}
function toggle(k,id,max){var a=list(k),i=a.indexOf(id);if(i>=0)a.splice(i,1);else{if(max&&a.length>=max){toast('비교는 '+max+'장까지 담을 수 있습니다');return}a.push(id)}if(!S.set(k,a))toast('이 브라우저에서는 저장할 수 없습니다');sync();document.dispatchEvent(new CustomEvent('cg:'+k))}
document.addEventListener('click',function(e){var b=e.target.closest('[data-cmp],[data-save],[data-mine]');if(!b)return;if(b.dataset.cmp)toggle('compare',b.dataset.cmp,3);else if(b.dataset.save)toggle('saved',b.dataset.save);else toggle('mine',b.dataset.mine)});
window.CGX={S:S,R:R,D:D,by:by,$:$,$$:$$,esc:esc,won:won,toast:toast,list:list,sync:sync,toggle:toggle,
  fee:function(n){return n%10000===0?n/10000+'만원':n>=10000?Math.floor(n/10000)+'만 '+(n%10000/1000)+'천원':n/1000+'천원'},
  url:function(id){return R+'card/'+id+'/index.html'}};
sync();
var pid=document.body.dataset.card;if(pid&&by[pid]){var a=list('recent').filter(function(x){return x!==pid});a.unshift(pid);S.set('recent',a.slice(0,8))}
if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
})();
