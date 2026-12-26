/* 예상 할인액 계산. 사이트와 build/tables.js가 함께 씁니다. */
(function(root){
var LITER=1700;
function at(v,k){return Array.isArray(v)?v[Math.min(k,v.length)-1]:v}
function run(card,rules,sp,k){
  var rem={},caps={},tot=0,used=0,by={},hit={};for(var c in sp)rem[c]=sp[c];
  var ex=card.ex||[],bx=card.bx||[];
  rules.filter(function(r){return !r.base&&(r.t===undefined?1:r.t)<=k}).forEach(function(r,i){
    var free=r.t===0,tier=k||1,rate=r.w?r.w/LITER*100:r.r,cap=r.cap===null||r.cap===undefined?Infinity:at(r.cap,tier),key=r.g||'r'+i;
    if(!(key in caps))caps[key]=cap;
    var lim=r.lim?at(r.lim,tier):Infinity;
    r.c.forEach(function(c){
      var a=Math.min(rem[c]||0,lim);if(!a)return;var d,u;
      if(r.fix){var n=Math.min(Math.floor(a/r.per),at(r.cnt,tier));d=n*at(r.fix,tier);u=n*r.per}
      else{d=Math.min(a*rate/100,caps[key]);u=rate?d/rate*100:0;caps[key]-=d;lim-=a}
      if(!d)return;tot+=d;by[c]=(by[c]||0)+d;if(!r.add)rem[c]-=u;if(!free&&ex.indexOf(c)<0)used+=u;
    });
  });
  rules.filter(function(r){return r.base&&r.t<=k}).forEach(function(r){for(var c in rem)if(bx.indexOf(c)<0&&rem[c]>0){var d=rem[c]*r.r/100;tot+=d;by[c]=(by[c]||0)+d}});
  var q=0;for(var c2 in sp)if(ex.indexOf(c2)<0)q+=sp[c2];if(card.dx)q-=used;
  return{total:tot,by:by,qual:q};
}
function combos(card){var l=[card.r||[]];(card.opt||[]).forEach(function(o){var n=[];l.forEach(function(a){o.forEach(function(b){n.push(a.concat(b))})});l=n});return l}
/* sp: 영역별 한 달 금액. force를 주면 실적 조건을 이미 채운 것으로 봅니다(첫 달 혜택 등). */
function calc(card,sp,force){
  if(card.calc===0)return null;
  var best=null,T=card.T||[];
  combos(card).forEach(function(rules,i){
    for(var k=T.length;k>=0;k--){var x=run(card,rules,sp,k);
      if(k===0||x.qual>=T[k-1]||(force&&k<=force)){x.tier=k;x.opt=i;if(!best||x.total>best.total)best=x;break}}
  });
  var pv=card.pv||1;best.month=Math.floor(best.total*pv);for(var c in best.by)best.by[c]*=pv;
  best.year=best.month*12;best.net=best.year-card.fee;
  best.need=T[best.tier]?Math.max(0,Math.ceil(T[best.tier]-best.qual)):0;
  return best;
}
/* 두 장을 나눠 쓸 때: 영역마다 더 유리한 카드로 옮겨 가며 찾습니다. */
function pair(a,b,sp){
  var cs=Object.keys(sp).filter(function(c){return sp[c]>0}),best=null;
  function val(as){var x={},y={};cs.forEach(function(c){(as[c]?y:x)[c]=sp[c]});var p=calc(a,x),q=calc(b,y);return{net:p.net+q.net,month:p.month+q.month,a:p,b:q,as:as}}
  var ra=calc(a,sp).by,rb=calc(b,sp).by,starts=[{},{},{}];cs.forEach(function(c){starts[1][c]=1;if((rb[c]||0)>(ra[c]||0))starts[2][c]=1});
  starts.forEach(function(s){var cur=val(s),go=true,g=0;while(go&&g++<12){go=false;cs.forEach(function(c){var t={};for(var z in cur.as)t[z]=cur.as[z];if(t[c])delete t[c];else t[c]=1;var v=val(t);if(v.net>cur.net+1){cur=v;go=true}})}if(!best||cur.net>best.net)best=cur});
  return best;
}
/* 연회비를 넘기는 데 필요한 한 달 이용액. 소비 비율은 그대로 두고 늘려 봅니다. */
function even(card,sp){var s=0;for(var c in sp)s+=sp[c];if(!s||card.calc===0)return null;
  for(var m=10000;m<=3000000;m+=10000){var y={};for(var d in sp)y[d]=sp[d]*m/s;if(calc(card,y).net>=0)return m}return null}
var E={calc:calc,pair:pair,even:even,LITER:LITER};
if(typeof module!=='undefined')module.exports=E;else root.CardCalc=E;
})(typeof window!=='undefined'?window:this);
