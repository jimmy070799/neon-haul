// Neon Haul original score. Rebuild all:  node tools/music.mjs   one:  node tools/music.mjs race
// Everything is synthesised from the notes below. A shared five-note motif (1 5 b7 5 4) links title, blackout and ending.
import {Song} from './synth.mjs'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const OUT=path.join(path.dirname(fileURLToPath(import.meta.url)),'..','assets','music'); fs.mkdirSync(OUT,{recursive:true});
const m=[0,3,7],M=[0,4,7],s2=[0,2,7],m7=[0,3,7,10],M7=[0,4,7,11],a9=[0,3,7,14];
const T={
 // slow, wide and rainy
 title:{bpm:84,bars:20,seed:3,ch:[[45,a9],[41,M7],[48,M],[43,s2],[45,a9],[41,M7],[38,m7],[40,m]],lead:[[0,69,1.5],[1.5,76,1.5],[3,79,.5],[3.5,76,.5],[4,74,3],[8,72,1.5],[9.5,76,1],[10.5,79,1],[12,74,3.5],[16,69,1.5],[17.5,76,1.5],[19,79,.5],[19.5,76,.5],[20,81,3],[24,77,1.5],[25.5,76,1.5],[27,74,1],[28,71,3.5]],
  arp:{cut:1500,g:.06,step:.5},bass:'long',drum:'half',dfrom:4,lfrom:8,lv:'flute',bell:1},
 // story cruise A: relaxed four-on-the-floor
 cruise1:{bpm:104,bars:24,seed:5,ch:[[40,m7],[48,M7],[43,M],[38,s2],[40,m7],[48,M7],[45,m7],[47,m]],lead:[[0,71,.75],[.75,74,.75],[1.5,76,2],[4,79,.75],[4.75,76,.75],[5.5,74,2],[8,71,.75],[8.75,74,.75],[9.5,79,1.5],[11.5,78,.5],[12,74,3],[16,71,.75],[16.75,74,.75],[17.5,76,2],[20,79,.75],[20.75,83,.75],[21.5,81,2],[24,79,1],[25,76,1],[26,72,1],[27,76,1],[28,75,3]],
  arp:{cut:2200,g:.075,step:.25},bass:'eighth',drum:'four',dfrom:0,lfrom:8,lv:'saw'},
 // story cruise B: night bus feel, syncopated
 cruise2:{bpm:96,bars:20,seed:8,ch:[[38,m7],[46,M7],[41,M],[36,s2],[38,m7],[43,m7],[46,M7],[45,m]],lead:[[0,77,1],[1.5,74,.5],[2,72,1.5],[4.5,74,.5],[5,77,.5],[5.5,81,2],[8,79,1],[9.5,77,.5],[10,72,1.5],[12.5,74,.5],[13,72,.5],[13.5,67,2],[16,77,1],[17.5,74,.5],[18,72,1.5],[20.5,74,.5],[21,77,.5],[21.5,82,2],[24,81,1],[25.5,77,.5],[26,74,1.5],[28,73,3]],
  arp:{cut:1700,g:.07,step:.5,off:.25},bass:'sync',drum:'break',dfrom:2,lfrom:8,lv:'bell'},
 race:{bpm:138,bars:32,seed:11,ch:[[42,m],[42,m],[38,M],[40,s2],[42,m],[45,M],[38,M],[37,m]],lead:[[0,78,.5],[.75,78,.25],[1,81,.5],[1.5,83,.5],[2,85,1.5],[4,83,.5],[4.5,81,.5],[5,78,1.5],[8,78,.5],[8.75,78,.25],[9,81,.5],[9.5,83,.5],[10,86,1.5],[12,85,.5],[12.5,83,.5],[13,80,1.5],[16,78,.5],[16.75,78,.25],[17,81,.5],[17.5,83,.5],[18,85,1.5],[20,88,1],[21,85,1],[22,81,1.5],[24,86,1],[25,85,1],[26,81,1],[27,78,1],[28,80,2],[30,77,1.5]],
  arp:{cut:3200,g:.085,step:.25},bass:'gallop',drum:'four',dfrom:0,lfrom:8,lv:'saw',fill:1},
 chase:{bpm:128,bars:28,seed:14,ch:[[36,m],[36,m],[37,M],[36,m],[36,m],[44,M],[41,m],[43,M]],lead:[[0,72,.25],[.5,72,.25],[1,73,.25],[1.5,72,1],[4,72,.25],[4.5,72,.25],[5,75,.25],[5.5,73,1],[8,77,1.5],[9.5,75,.5],[10,73,1.5],[12,72,3],[16,84,.25],[16.5,84,.25],[17,85,.25],[17.5,84,1],[20,80,1],[21,79,1],[22,75,1.5],[24,77,1],[25,80,1],[26,84,1.5],[28,83,3]],
  arp:{cut:1300,g:.09,step:.25,low:1},bass:'gallop',drum:'break',dfrom:0,lfrom:4,lv:'brass',toms:1},
 // blackout finale: starts with almost nothing, the grid returns bar by bar
 blackout:{bpm:116,bars:28,seed:17,ch:[[45,m],[45,m],[41,M],[40,m],[45,m],[48,M],[41,M7],[40,M]],lead:[[0,69,1],[1,76,1],[2,79,.5],[2.5,76,.5],[3,74,1],[4,76,3],[8,77,1],[9,76,1],[10,72,1],[11,69,1],[12,71,3],[16,81,1],[17,88,1],[18,91,.5],[18.5,88,.5],[19,86,1],[20,84,3],[24,81,1.5],[25.5,84,1.5],[27,88,1],[28,83,3]],
  arp:{cut:2000,g:.075,step:.25,from:4},bass:'eighth',drum:'four',dfrom:8,lfrom:4,lv:'brass',toms:1,gong:1},
 ending:{bpm:92,bars:20,seed:20,ch:[[48,M7],[43,M],[45,m7],[41,M7],[48,M],[43,s2],[41,M7],[43,M]],lead:[[0,72,1.5],[1.5,79,1.5],[3,83,.5],[3.5,79,.5],[4,77,1],[5,74,2.5],[8,76,1.5],[9.5,79,1],[10.5,84,1],[12,81,3.5],[16,72,1.5],[17.5,79,1.5],[19,83,.5],[19.5,79,.5],[20,86,3],[24,84,1.5],[25.5,81,1.5],[27,76,1],[28,74,3.5]],
  arp:{cut:2400,g:.07,step:.5},bass:'eighth',drum:'half',dfrom:4,lfrom:4,lv:'saw',bell:1},
 roam:{bpm:110,bars:28,seed:23,ch:[[43,m7],[39,M7],[46,M],[41,s2],[43,m7],[48,m7],[39,M7],[38,m]],lead:[[1,74,.5],[1.5,77,.5],[2,79,1.5],[5,82,.5],[5.5,79,.5],[6,77,1.5],[9,74,.5],[9.5,77,.5],[10,82,1.5],[12.5,81,.5],[13,77,2],[17,74,.5],[17.5,77,.5],[18,79,1.5],[20,84,1],[21,82,1],[22,79,1.5],[25,79,.5],[25.5,82,.5],[26,86,1.5],[28,81,3]],
  arp:{cut:2600,g:.07,step:.25,off:.25},bass:'sync',drum:'four',dfrom:4,lfrom:12,lv:'flute',bell:1},
};
for(const [name,c] of Object.entries(T)){ if(process.argv[2]&&process.argv[2]!==name) continue;
  const b=60/c.bpm, bar=4*b, len=c.bars*bar, S=new Song(len,{seed:c.seed}), D=new Song(len,{seed:c.seed+100}); const kicks=[]; const last=c.bars-1;
  for(let i=0;i<c.bars;i++){ const [r,iv]=c.ch[i%c.ch.length], t=i*bar, ph=i/c.bars;
    const up=r<42?r+24:r+12; S.pad(t,iv.map(x=>up+x),bar*.98,{cut:700+500*Math.sin(ph*Math.PI),gain:.062});
    // arpeggio climbs and falls through two octaves with a slow filter swell
    const A=c.arp; if(i>=(A.from||0)){ const seq=[...iv,iv[0]+12,...iv.slice(1).map(x=>x+12)], pat=[0,2,1,3,2,4,3,1], base=A.low?r+12:r+24; let k=0;
      for(let q=A.off||0;q<4;q+=A.step,k++){ const n=seq[pat[k%8]%seq.length]; S.saw(t+q*b,base+n,A.step*b*.55,{cut:A.cut*(.6+.6*Math.sin(ph*Math.PI*2+1)**2),env:1500,gain:A.g*(k%4?.8:1.1),rel:.1,wet:.35,pan:k%2?.45:-.45,det:.004}); } }
    const bs=r<40?r:r-12, B=(q,d,n=bs,g=1)=>{ S.sub(t+q*b,n,d*b,{gain:.17*g}); S.saw(t+q*b,n+12,d*b*.9,{cut:380,env:900,gain:.13*g,wet:.04,det:.003,rel:.04}); };
    if(c.bass==='long'){ if(i>=2) B(0,3.6); } else if(c.bass==='eighth') for(let q=0;q<4;q+=.5) B(q,.42,q===3.5?bs+12:bs,q%1?.85:1);
    else if(c.bass==='sync') for(const [q,d,o] of [[0,.7,0],[.75,.45,0],[1.5,.7,0],[2.5,.4,12],[3,.4,0],[3.5,.4,7]]) B(q,d,bs+o); else for(let q=0;q<4;q++){ B(q,.2); B(q+.5,.2); B(q+.75,.2,bs+(q===3?12:0),.9); }
    if(i>=c.dfrom&&!(c.fill&&i===last&&0)){ const K=q=>{ kicks.push(t+q*b); D.kick(t+q*b,{gain:.5}); }, SN=(q,g=.3)=>{ D.snare(t+q*b,{gain:g,wet:.55}); };
      if(c.drum==='four'){ [0,1,2,3].forEach(K); SN(1); SN(3); for(let q=0;q<4;q+=.25) D.hat(t+q*b,{gain:q%1===.5?.10:.045,open:q%1===.5&&i%2===1,pan:.2}); }
      else if(c.drum==='half'){ K(0); K(2.5); SN(2,.32); for(let q=0;q<4;q+=.5) D.hat(t+q*b,{gain:q%1?.075:.045,pan:-.2}); }
      else { K(0); K(.75); K(2.5); if(i%2) K(3.5); SN(1); SN(3); SN(3.75,.09); for(let q=0;q<4;q+=.25) D.hat(t+q*b,{gain:q%.5?.035:.08,pan:.25}); }
      if(i%8===7) for(let q=0;q<4;q++) D.tom(t+(3+q*.25)*b,[150,125,100,80][q],{gain:.28,pan:.5-q*.33});
      if(i%8===0) D.noise(t,1.8,{hp:3500,lp:14000,dec:2.4,gain:.10,wet:.6}); }
    if(c.toms&&i%2===0) for(const q of [0,1.5,3]) D.tom(t+q*b,62,{gain:.22});
    if(i%8===7) S.noise(t+2*b,2*b,{hp:900,lp:9000,dec:-1.2,gain:.012,wet:.5}); // riser into the next section
    if(c.bell&&i%2===0) S.bell(t+3.5*b,up+12+iv[2],{gain:.05,pan:.6}); }
  // lead: call, rest, answer. Phrase is 8 bars; it plays from lfrom and always leaves the last bars to breathe
  for(let p=c.lfrom;p<c.bars-3;p+=8) for(const [q,n,d] of c.lead){ const t=p*bar+q*b; if(t>=len-2*b) continue; const D2=d*b*.95;
    for(const [dt,g,pan] of [[0,1,0],[.75*b,.32,.5],[1.5*b,.14,-.5]]) if(c.lv==='flute') S.flute(t+dt,n,D2,{gain:.11*g,pan}); else if(c.lv==='bell') S.bell(t+dt,n,{gain:.12*g,pan,dur:1.8}); else if(c.lv==='brass') S.brass(t+dt,n-12,D2,{gain:.17*g,pan}); else S.saw(t+dt,n,D2,{cut:2100,env:1400,att:.02,gain:.12*g,wet:.45,pan,det:.005}); }
  if(c.gong) D.gong(0,{gain:.2});
  // sidechain: pads, arps and bass duck under every kick, then the drums are added
  const duck=new Float32Array(S.n).fill(1); for(const k of kicks){ const s=Math.round(k*44100), N=Math.round(.28*44100); for(let i=0;i<N;i++){ const x=(s+i)%S.n; duck[x]=Math.min(duck[x],.42+.58*Math.min(1,i/N)**1.3); } }
  for(const ch of ['L','R','wl','wr']) for(let i=0;i<S.n;i++) S[ch][i]=S[ch][i]*(ch[0]==='w'?.5+.5*duck[i]:duck[i])+D[ch][i];
  S.save(path.join(OUT,name+'.mp3'),{kbps:112,size:name==='title'||name==='ending'?1.9:1.4});
}
