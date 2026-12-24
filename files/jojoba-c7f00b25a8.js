// JOJOBA Town: roofs open while you are inside, and the village talks to you
const rooms=["roof-hall", "roof-cafe", "roof-home", "roof-games", "roof-cinema", "roof-office", "roof-team1", "roof-team2", "roof-team3", "roof-team4", "roof-wc"];
const say={
 "say-welcome": "Welcome to JOJOBA Town! I am Eshan, your host, and today you are on holiday. Follow the lane past the big tree, then up and right to my chalet. The fire is on.",
 "say-chalet": "Khush amdeed! Welcome to my chalet. Sit by the fire, the chai is hot and the biryani is ready.",
 "say-hunt": "GIFT HUNT: 3 presents, one for each guest, and each hides a letter. 1: by the wooden barn in the west. 2: out on the ice. 3: past the reindeer. Bring your letters to Eshan by the fire!",
 "say-gift-1": "You found a present! Your letter is J. Take it to Eshan by the fire in his chalet.",
 "say-gift-2": "You found a present! Your letter is O. Take it to Eshan by the fire in his chalet.",
 "say-gift-3": "You found a present! Your letter is Y. Take it to Eshan by the fire in his chalet."
};
WA.onInit().then(()=>{
  for(const r of rooms){
    const show=()=>{WA.room.showLayer(r);WA.room.showLayer(r+'-lights')},hide=()=>{WA.room.hideLayer(r);WA.room.hideLayer(r+'-lights')};
    show();WA.room.area.onEnter(r).subscribe(hide);WA.room.area.onLeave(r).subscribe(show);
  }
  for(const k in say){
    WA.room.area.onEnter(k).subscribe(()=>WA.ui.banner.openBanner({id:k,text:say[k],bgColor:'#5a3222',textColor:'#fff4d6',closable:true,timeToClose:0}));
    WA.room.area.onLeave(k).subscribe(()=>WA.ui.banner.closeBanner());
  }
});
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
