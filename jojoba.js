// JOJOBA Town: roofs open while you are inside, and the village talks to you
const rooms=["roof-hall", "roof-cafe", "roof-home", "roof-games", "roof-cinema", "roof-office", "roof-team1", "roof-team2", "roof-team3", "roof-team4", "roof-wc"];
const say={
 "say-welcome": "Welcome to JOJOBA Town! I am Eshan, your host, and today you are on holiday. Follow the lane up to the big tree and look around.",
 "say-hunt": "GIFT HUNT: 4 presents are hidden around the village and each one holds a letter. The first is on the west side, near the wooden barn.",
 "say-gift-1": "You found gift 1! Your letter is S. Next: walk out onto the ice.",
 "say-gift-2": "You found gift 2! Your letter is N. Next: look past the reindeer.",
 "say-gift-3": "You found gift 3! Your letter is O. Last one: it is warm inside, by the food in Eshan's chalet.",
 "say-gift-4": "You found gift 4! Your letter is W. Put them together and be the first to shout the word at the big tree!"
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
