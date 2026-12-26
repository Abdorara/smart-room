// Film the site's own interface, state by state, without its 3D canvas
(async()=>{const L=require('./lib'),fs=require('fs');fs.mkdirSync('ui',{recursive:true});const o=await L.open({viewport:{width:390,height:806},dpr:3});const p=o.page;await p.addInitScript(()=>{self.still=1});await p.goto(o.base+'/site/index.html');await p.waitForFunction(()=>self.nouar);await p.waitForTimeout(800);
await p.addStyleTag({content:'*{transition:none!important;caret-color:transparent!important}#gl{visibility:hidden}html,body,#build{background:transparent!important}'});
const st=[];const cap=async(n,press)=>{if(press)await p.evaluate(q=>{document.querySelector(q).style.transform='scale(.84)'},press);await p.waitForTimeout(120);await p.screenshot({path:`ui/${n}.png`,omitBackground:true});if(press)await p.evaluate(q=>{document.querySelector(q).style.transform=''},press);
 st.push({n,...await p.evaluate(()=>({sum:document.querySelector('#sum').textContent,cnt:document.querySelector('#cnt').textContent,bg:getComputedStyle(document.querySelector('#build')).getPropertyValue('--bg'),order:decodeURIComponent(document.querySelector('#order').href.split('text=')[1]),stems:S.stems,paper:S.paper,msg:S.msg}))})};
const pos=async q=>p.evaluate(q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]},q);
await p.evaluate(()=>scrollTo(0,0));await cap('s0');await cap('s0p','[data-k=orange] .add img');
for(let i=1;i<=3;i++){await p.click('[data-k=orange] .add');await p.mouse.move(5,5);await p.evaluate(()=>document.activeElement.blur());await cap('a'+i);await cap('a'+i+'p','[data-k=orange] .add img')}
for(const k of ['green','blush']){await p.click(`label[for=p-${k}]`);await p.evaluate(()=>document.activeElement.blur());await cap('p-'+k)}
const m='For you, Mama';await p.click('#msg');for(let i=0;i<=m.length;i++){await p.fill('#msg',m.slice(0,i));await cap('m'+i)}
await p.evaluate(()=>document.activeElement.blur());await cap('m-end');await cap('m-press','#order');
const P={};for(const [k,q] of Object.entries({orange:'[data-k=orange] .add img',green:'label[for=p-green]',blush:'label[for=p-blush]',msg:'#msg',order:'#order',fl:'#fl',say:'.say'}))P[k]=await pos(q);
P.pickTop=await p.evaluate(()=>document.querySelector('#pick').getBoundingClientRect().top);P.sayBottom=await p.evaluate(()=>document.querySelector('.say').getBoundingClientRect().bottom);
await p.addStyleTag({content:'body{background:#fff!important}'});await p.evaluate(()=>{document.querySelectorAll('img').forEach(i=>i.loading='eager');document.querySelector('.far>img').style.transform='none'});await p.waitForTimeout(700);
await p.evaluate(()=>document.querySelector('#ready').scrollIntoView({behavior:'instant'}));P.readyTop=await p.evaluate(()=>scrollY);await p.screenshot({path:'ui/page.jpg',type:'jpeg',quality:94,fullPage:true});
fs.writeFileSync('ui/ui.json',JSON.stringify({st,P},null,1));console.log(JSON.stringify(P),st.length,st.at(-1).order);await o.close()})()
