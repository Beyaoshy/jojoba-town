// Corner clock: each visitor's own local time, and minutes since they arrived
const clockPage=`<!doctype html><meta charset="utf-8"><style>
html,body{margin:0;height:100%;background:transparent;overflow:hidden}
#c{box-sizing:border-box;width:100%;height:100%;border:3px solid #34201a;border-radius:8px;background:linear-gradient(#80502f,#5f3a24);box-shadow:inset 0 0 0 2px #a86c42;color:#fff4d6;font-family:Verdana,sans-serif;text-align:center;padding-top:9px}
#t{font-size:25px;line-height:28px;font-weight:700;color:#ffd66e;text-shadow:0 2px 0 #34201a}
#e{font-size:11px;line-height:16px;margin-top:3px}
</style><div id="c"><div id="t"></div><div id="e"></div></div><script>
var s=Date.now();function k(){var d=new Date(),m=Math.floor((d-s)/60000),h=Math.floor(m/60);
document.getElementById("t").textContent=d.toLocaleTimeString([],{hour:"numeric",minute:"2-digit"});
document.getElementById("e").textContent="In the village: "+(h?h+"h ":"")+(m%60)+" min"}k();setInterval(k,1000)<\/script>`;
WA.onInit().then(()=>WA.ui.website.open({url:'data:text/html;charset=utf-8,'+encodeURIComponent(clockPage),visible:true,allowApi:false,allowPolicy:'',position:{vertical:'bottom',horizontal:'left'},size:{width:'172px',height:'74px'},margin:{bottom:'14px',left:'14px'}})).catch(e=>console.error('JOJOBA clock',e));
