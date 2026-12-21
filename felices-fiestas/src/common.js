/* Piezas compartidas: nombre personalizado (#maria-jose), música de caja de música y botón de sonido */
const EF=(()=>{
const ACC={maria:"María",jose:"José",ramon:"Ramón",angel:"Ángel",angeles:"Ángeles",adrian:"Adrián",andres:"Andrés",ines:"Inés",sofia:"Sofía",lucia:"Lucía",raul:"Raúl",ruben:"Rubén",hector:"Héctor",oscar:"Óscar",victor:"Víctor",monica:"Mónica",veronica:"Verónica",angelica:"Angélica",martin:"Martín",julian:"Julián",sebastian:"Sebastián",tomas:"Tomás",nicolas:"Nicolás",jesus:"Jesús",joaquin:"Joaquín",agustin:"Agustín",ivan:"Iván",simon:"Simón",german:"Germán",efrain:"Efraín",cesar:"César",fatima:"Fátima",belen:"Belén",rocio:"Rocío",concepcion:"Concepción",asuncion:"Asunción",garcia:"García",lopez:"López",gonzalez:"González",rodriguez:"Rodríguez",hernandez:"Hernández",martinez:"Martínez",sanchez:"Sánchez",perez:"Pérez",gomez:"Gómez",diaz:"Díaz",fernandez:"Fernández",jimenez:"Jiménez",gutierrez:"Gutiérrez",ramirez:"Ramírez",alvarez:"Álvarez",dominguez:"Domínguez",vazquez:"Vázquez",velazquez:"Velázquez",marquez:"Márquez",suarez:"Suárez",chavez:"Chávez",nunez:"Núñez",munoz:"Muñoz",ibanez:"Ibáñez",yanez:"Yáñez",avila:"Ávila",beltran:"Beltrán",leon:"León",rincon:"Rincón",calderon:"Calderón",acuna:"Acuña",ordonez:"Ordóñez",pena:"Peña",cardenas:"Cárdenas",alarcon:"Alarcón"};
const SMALL={y:1,e:1,de:1,del:1,la:1,las:1,los:1};
const decode=s=>s.split("-").filter(Boolean).map((w,i)=>{w=w.toLowerCase();return ACC[w]||(i&&SMALL[w]?w:w[0].toUpperCase()+w.slice(1))}).join(" ");
const tag=location.hash.slice(1);
const name=(new URLSearchParams(location.search).get("n")||"").trim()||(tag&&tag!=="video"?decode(tag):"");
const auto=tag==="video";
const still=matchMedia("(prefers-reduced-motion: reduce)").matches;

let ac,master,muted=false,playing=false;
/* instrumentos sintetizados */
const env=(g,t,v,a,d)=>{g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+a);g.gain.exponentialRampToValueAtTime(.0001,t+d)};
const osc=(type,f,t,d,dest,gain=1,detune=0)=>{const o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.value=f;o.detune.value=detune;g.gain.value=gain;o.connect(g);g.connect(dest);o.start(t);o.stop(t+d+.1);return o};
const INST={
 box:(f,t,d,v,g)=>{env(g,t,v,.01,d);osc("sine",f,t,d,g);osc("triangle",f*2.01,t,d,g,.25)},
 piano:(f,t,d,v,g)=>{d=Math.min(d+.6,3.2);env(g,t,v,.006,d);osc("sine",f,t,d,g);osc("sine",f*2,t,d,g,.35);osc("sine",f*3,t,d*.5,g,.12);osc("triangle",f,t,d,g,.15,4)},
 bell:(f,t,d,v,g)=>{d=Math.max(d,2.4);env(g,t,v,.003,d);osc("sine",f,t,d,g);osc("sine",f*2.76,t,d*.6,g,.32);osc("sine",f*5.4,t,d*.3,g,.12);osc("sine",f*.5,t,d,g,.15)},
 harp:(f,t,d,v,g)=>{d=Math.max(d,1.2);const lp=ac.createBiquadFilter();lp.type="lowpass";lp.frequency.value=f*4;lp.connect(g);env(g,t,v,.004,d);osc("triangle",f,t,d,lp);osc("sine",f*2,t,d*.4,lp,.3)},
 flute:(f,t,d,v,g)=>{g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.09);g.gain.setValueAtTime(v*.85,t+Math.max(.1,d-.15));g.gain.linearRampToValueAtTime(0,t+d+.12);
   const o=osc("sine",f,t,d+.12,g);osc("triangle",f,t,d+.12,g,.18);const l=ac.createOscillator(),lg=ac.createGain();l.frequency.value=5;lg.gain.value=f*.006;l.connect(lg);lg.connect(o.frequency);l.start(t+.2);l.stop(t+d+.2)},
 pad:(f,t,d,v,g)=>{const lp=ac.createBiquadFilter();lp.type="lowpass";lp.frequency.value=900;lp.connect(g);
   g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.7);g.gain.setValueAtTime(v,t+d-.2);g.gain.linearRampToValueAtTime(0,t+d+.8);
   osc("sawtooth",f,t,d+.8,lp,.5,-7);osc("sawtooth",f,t,d+.8,lp,.5,7)}
};
const note=(f,t,d=1.8,v=.16,inst="box")=>{const g=ac.createGain();g.connect(master);INST[inst](f,t,d,v,g)};
const hz=m=>440*2**((m-69)/12);
const tri=(r,min)=>[r,r+(min?3:4),r+7];
/* canción por defecto: caja de música (Re mayor) */
const DEF={beat:.42,bar:3,mel:[[74,1],[73,.5],[71,.5],[69,1],[66,1],[67,.5],[69,.5],[71,2],[74,1],[76,.5],[78,.5],[79,1],[78,1],[76,.5],[74,.5],[76,2],
 [78,1],[76,.5],[74,.5],[71,1],[73,1],[74,.5],[76,.5],[78,2],[79,1],[78,.5],[76,.5],[74,1],[73,1],[71,.5],[73,.5],[74,3]],
 chords:[[50],[47,1],[43],[45],[50],[47,1],[43],[45],[47,1],[43],[50],[45],[43],[45],[50],[50]],melInst:"box",melVol:.13,style:"waltz",accInst:"box",chime:[86,90,93,98]};
const SG=typeof SONG!=="undefined"?SONG:DEF;
const song=t0=>{const b=SG.beat,bar=SG.bar*b;let t=t0;
 for(const[m,l]of SG.mel){if(m)note(hz(m),t,l*b*1.6,SG.melVol,SG.melInst);t+=l*b}
 SG.chords.forEach(([r,mi],i)=>{const c=tri(r,mi),T=t0+i*bar,A=SG.accInst;
  if(SG.style==="waltz"){note(hz(r-12),T,b*3,.09,A);note(hz(c[1]),T+b,b,.04,A);note(hz(c[2]),T+b,b,.04,A);note(hz(c[1]),T+2*b,b,.04,A);note(hz(c[2]),T+2*b,b,.04,A)}
  else if(SG.style==="arp"){[0,2,4,1,4,2].forEach((k,j)=>note(hz([c[0],c[1],c[2],c[0]+12,c[1]+12][k]),T+j*b,b*2,.05,A));note(hz(r-12),T,bar,.05,"harp")}
  else{c.forEach(m=>note(hz(m),T,bar,.022,"pad"));note(hz(r-12),T,bar,.03,"pad");[0,1,2,3,2,1,0,1].forEach((k,j)=>note(hz([c[0],c[1],c[2],c[0]+12][k]+12),T+j*bar/8,bar/4,.045,A))}});
 return Math.max(t-t0,SG.chords.length*bar)+1.2};
const chime=(seq=SG.chime,v=.07)=>{if(!ac||muted)return;const t=ac.currentTime+.03;seq.forEach((m,i)=>note(hz(m),t+i*.09,2.2,v,"bell"))};
const click=()=>{if(!ac||muted)return;const t=ac.currentTime;[1200,700].forEach((f,i)=>note(f,t+i*.07,.12,.12))};
const whoosh=(d=1.2,v=.25)=>{if(!ac||muted)return;const t=ac.currentTime,n=ac.sampleRate*d,b=ac.createBuffer(1,n,ac.sampleRate),x=b.getChannelData(0);for(let i=0;i<n;i++)x[i]=Math.random()*2-1;
 const src=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();src.buffer=b;f.type="bandpass";f.Q.value=1.4;f.frequency.setValueAtTime(300,t);f.frequency.exponentialRampToValueAtTime(5000,t+d*.6);f.frequency.exponentialRampToValueAtTime(1200,t+d);
 g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+d*.5);g.gain.linearRampToValueAtTime(0,t+d);src.connect(f);f.connect(g);g.connect(master);src.start(t)};
const shimmer=(d=1.6,n=14,v=.035)=>{if(!ac||muted)return;const t=ac.currentTime,P=SG.chime||[84,88,91,96];for(let i=0;i<n;i++)note(hz(P[i%P.length]+12*(Math.random()<.5?0:1)),t+Math.random()*d,1.6,v,"bell")};
/* cascabeles de trineo: sacudidas rítmicas de campanitas metálicas */
const jingle=(d=1.2,v=.05)=>{if(!ac||muted)return;const t0=ac.currentTime+.02,hp=ac.createBiquadFilter();hp.type="highpass";hp.frequency.value=2200;hp.connect(master);
 for(let s=0;s<d/.13;s++){const t=t0+s*.13+(s%2?.02:0),k=Math.sin(Math.PI*(s*.13)/d);for(let j=0;j<5;j++){const f=2600+Math.random()*3800,g=ac.createGain(),tt=t+Math.random()*.025;
  g.gain.setValueAtTime(0,tt);g.gain.linearRampToValueAtTime(v*k*.5,tt+.002);g.gain.exponentialRampToValueAtTime(.0001,tt+.18);g.connect(hp);osc("sine",f,tt,.2,g);osc("sine",f*1.47,tt,.12,g,.5)}}};
const loop=()=>{if(!playing)return;setTimeout(loop,song(ac.currentTime+.05)*1000)};
const btn=document.getElementById("snd");
const draw=()=>{btn.innerHTML=muted?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 9l5 6M22 9l-5 6"/></svg>':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 8a5 5 0 0 1 0 8M19.5 5.5a8.5 8.5 0 0 1 0 13"/></svg>'};
btn.onclick=()=>{muted=!muted;if(master)master.gain.setTargetAtTime(muted?0:1,ac.currentTime,.2);draw()};
const startAudio=(delay=2.4)=>{try{if(!ac){ac=new (window.AudioContext||window.webkitAudioContext)();master=ac.createGain();
  const rv=ac.createDelay();rv.delayTime.value=.23;const fb=ac.createGain();fb.gain.value=.28;master.connect(rv);rv.connect(fb);fb.connect(rv);rv.connect(ac.destination);master.connect(ac.destination)}
 ac.resume();if(!playing){playing=true;setTimeout(loop,delay*1000)}if(!auto)btn.hidden=false;draw()}catch(e){}};
if(name)document.querySelectorAll("[data-name]").forEach(e=>e.textContent=e.dataset.name.replace("{n}",name));
if(auto)document.body.classList.add("auto");
return {name,auto,still,startAudio,chime,click,whoosh,shimmer,jingle};
})();
