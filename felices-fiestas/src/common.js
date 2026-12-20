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
const note=(f,t,d=1.8,v=.16)=>{const o=ac.createOscillator(),o2=ac.createOscillator(),g=ac.createGain(),g2=ac.createGain();
 o.type="sine";o2.type="triangle";o.frequency.value=f;o2.frequency.value=f*2.01;g2.gain.value=.25;
 g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.01);g.gain.exponentialRampToValueAtTime(.0001,t+d);
 o.connect(g);o2.connect(g2);g2.connect(g);g.connect(master);o.start(t);o2.start(t);o.stop(t+d);o2.stop(t+d)};
const hz=m=>440*2**((m-69)/12);
const MEL=[[74,1],[73,.5],[71,.5],[69,1],[66,1],[67,.5],[69,.5],[71,2],[74,1],[76,.5],[78,.5],[79,1],[78,1],[76,.5],[74,.5],[76,2],
 [78,1],[76,.5],[74,.5],[71,1],[73,1],[74,.5],[76,.5],[78,2],[79,1],[78,.5],[76,.5],[74,1],[73,1],[71,.5],[73,.5],[74,3]];
const BASS=[50,47,43,45,50,47,43,45,47,43,50,45,43,45,50,50];
const song=t0=>{const b=.42;let t=t0;for(const[m,l]of MEL){note(hz(m),t,l*b*3,.13);t+=l*b}
 BASS.forEach((m,i)=>{note(hz(m),t0+i*b*3,b*3.2,.07);note(hz(m+7),t0+i*b*3+b,b*2,.035);note(hz(m+12),t0+i*b*3+b*2,b*2,.03)});return t-t0+1.5};
const chime=(seq=[86,90,93,98])=>{if(!ac||muted)return;const t=ac.currentTime+.03;seq.forEach((m,i)=>note(hz(m),t+i*.09,2.2,.07))};
const click=()=>{if(!ac||muted)return;const t=ac.currentTime;[1200,700].forEach((f,i)=>note(f,t+i*.07,.12,.12))};
const loop=()=>{if(!playing)return;setTimeout(loop,song(ac.currentTime+.05)*1000)};
const btn=document.getElementById("snd");
const draw=()=>{btn.innerHTML=muted?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 9l5 6M22 9l-5 6"/></svg>':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M17 8a5 5 0 0 1 0 8M19.5 5.5a8.5 8.5 0 0 1 0 13"/></svg>'};
btn.onclick=()=>{muted=!muted;if(master)master.gain.setTargetAtTime(muted?0:1,ac.currentTime,.2);draw()};
const startAudio=(delay=2.4)=>{try{if(!ac){ac=new (window.AudioContext||window.webkitAudioContext)();master=ac.createGain();
  const rv=ac.createDelay();rv.delayTime.value=.23;const fb=ac.createGain();fb.gain.value=.28;master.connect(rv);rv.connect(fb);fb.connect(rv);rv.connect(ac.destination);master.connect(ac.destination)}
 ac.resume();if(!playing){playing=true;setTimeout(loop,delay*1000)}if(!auto)btn.hidden=false;draw()}catch(e){}};
if(name)document.querySelectorAll("[data-name]").forEach(e=>e.textContent=e.dataset.name.replace("{n}",name));
if(auto)document.body.classList.add("auto");
return {name,auto,still,startAudio,chime,click};
})();
