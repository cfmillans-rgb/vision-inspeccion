/* Dibujo del edificio en corte de la portada.
   Uso, desde la raíz del repositorio:  node _herramientas/corte.js
   Escribe el SVG dentro de <svg class="p-corte"> en index.html. */
const fs=require('fs');
const R=(x,y,w,h,f,r=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}"${r?` rx="${r}"`:''}/>`;
const T='#0b1a2e';
const muebles={
 sofa:(x,y)=>R(x,y-34,86,24,'#0b62ad',6)+R(x-6,y-24,98,18,'#084a85',6)+R(x+2,y-6,5,6,T)+R(x+78,y-6,5,6,T),
 mesa:(x,y)=>R(x,y-34,74,5,T)+R(x+6,y-30,4,30,T)+R(x+64,y-30,4,30,T)+R(x+24,y-54,28,18,T,2)+R(x+27,y-51,22,12,'#6fd0ff')+R(x+36,y-37,4,4,T),
 cama:(x,y)=>R(x,y-40,6,40,T)+R(x+6,y-22,90,12,'#fff',3)+R(x+36,y-26,60,16,'#f2a08a',4)+R(x+6,y-11,90,5,T)+R(x+92,y-8,4,8,T)+R(x+9,y-31,22,10,'#d9ecf7',4),
 planta:(x,y)=>R(x,y-16,18,16,'#c4512f',2)+`<path d="M9 -16C-6 -30 -4 -46 2 -50 8 -40 9 -30 9 -16ZM9 -16C24 -28 26 -42 20 -50 12 -40 9 -30 9 -16Z" transform="translate(${x} ${y})" fill="#2e9a50"/>`,
 lamp:(x,y)=>`<path d="M${x} ${y}v22" stroke="${T}" stroke-width="2"/><path d="M${x-14} ${y+34}l7-12h14l7 12z" fill="${T}"/>`,
 vent:(x,y)=>R(x,y,50,38,'#8cc8ec')+`<path d="M${x+25} ${y}v38" stroke="#fff" stroke-width="3"/>`,
 gente:(x,y,c)=>`<circle cx="${x}" cy="${y-52}" r="7" fill="#8a5138"/>`+R(x-8,y-44,16,24,c,6)+R(x-7,y-22,6,22,T)+R(x+1,y-22,6,22,T),
 auto:(x,y,c)=>`<path d="M${x} ${y-10}v-16q0-6 8-8l18-4 16-16h44l18 18 16 4q8 2 8 8v14z" fill="${c}"/><path d="M${x+32} ${y-38}l12-11h16v11zM${x+65} ${y-49}h18l11 11H${x+65}z" fill="#d9ecf7"/><circle cx="${x+30}" cy="${y-9}" r="10" fill="${T}"/><circle cx="${x+100}" cy="${y-9}" r="10" fill="${T}"/>`};
let s='',i;
// lluvia
s+='<g class="p-lluvia" stroke="#6fd0ff" stroke-opacity=".38" stroke-width="2.5">';
// cada columna se repite cada (-30, 120): así la animación mueve todo el grupo y no se nota el salto
for(i=0;i<16;i++){const x0=i<5?-420+i*110:830+(i-5)*105;let p='';for(let k=-2;k<6;k++)p+=`M${x0-30*k} ${(i*47)%120+120*k}l-7 28`;s+=`<path d="${p}"/>`}
s+='</g>';
// suelo
s+=R(-2000,640,5440,1600,'#33241d')+R(-2000,640,5440,16,'#2e8c49')+R(-2000,656,5440,60,'#473229');
for(i=0;i<46;i++){const x=(i*173)%1700-130,y=770+(i*61)%125;if(x<840||x>1235)s+=`<ellipse cx="${x}" cy="${y}" rx="${5+i%4*3}" ry="${3+i%3*2}" fill="#5b4236"/>`}
const arb=(x,h,r)=>R(x-5,640-h,10,h,'#5b4236')+`<circle cx="${x}" cy="${640-h}" r="${r}" fill="#2e8c49"/><circle cx="${x+r*.55}" cy="${640-h+r*.5}" r="${r*.7}" fill="#24763c"/>`;
s+=arb(1310,120,52)+arb(1400,80,36)+arb(1560,140,60)+arb(700,52,30)+arb(-120,120,55);
for(const x of[60,130,250,420,480])s+=`<ellipse cx="${x}" cy="636" rx="34" ry="20" fill="#24763c"/>`;
// edificio
s+=R(852,122,380,520,T)+R(846,112,392,16,'#fff')+R(1120,78,64,34,'#dbe6f0')+R(1130,88,20,14,T);
const ps=['#fbf1de','#d9ecf7','#f6d9c9'];
for(let f=0;f<5;f++){const y=130+f*102,h=94,b=y+h;s+=R(860,y,176,h,ps[f%3])+R(1044,y,180,h,ps[(f+1)%3]);
 s+=muebles.vent(935,y+20)+muebles.vent(1110,y+20)+muebles.lamp(900,y)+muebles.lamp(1190,y);
 s+=[muebles.sofa(920,b)+muebles.planta(878,b)+muebles.mesa(1080,b)+muebles.gente(1190,b,'#f2542d'),
  muebles.cama(895,b)+muebles.sofa(1080,b)+muebles.planta(1192,b),
  muebles.mesa(930,b)+muebles.gente(1020,b,'#0b62ad')+muebles.cama(1090,b),
  muebles.sofa(910,b)+muebles.planta(1012,b)+muebles.mesa(1095,b),
  muebles.gente(960,b,'#2e8c49')+muebles.planta(880,b)+muebles.planta(1190,b)+R(1090,b-66,54,66,'#0b62ad')+R(1115,b-66,3,66,'#fff')][f]}
// mancha de humedad junto a la union abierta
s+=`<path d="M860 372c34 4 52 26 40 46 12 18-6 38-24 32-8 12-16 6-16 0z" fill="#7a5a34" opacity=".5"/>`;
// subterraneo
s+=R(852,640,380,156,'#8d99a8')+R(860,650,364,136,'#e6ebf0')+muebles.auto(885,784,'#f2542d')+muebles.auto(1065,784,'#0b62ad')+R(1036,650,12,136,'#8d99a8')+R(860,780,364,6,'#6fd0ff');
// decantadora, dren y sumidero
s+=R(652,656,92,150,'#c5ccd4')+R(664,668,68,126,'#1b2a3c')+R(664,712,68,82,'#3f9fd2')+`<path d="M664 762q34-14 68 2v30h-68z" fill="#8a6a45"/>`+R(646,648,104,12,'#8d99a8');
s+=R(60,706,592,60,'#7d6d62');for(i=0;i<150;i++)s+=`<circle cx="${66+(i*37)%580}" cy="${711+(i*23)%50}" r="${3+i%3}" fill="${['#b3a598','#9a8b7e','#cfc4b9'][i%3]}"/>`;
s+=R(552,640,20,84,'#0b62ad')+R(556,640,12,84,'#a9dcf7')+R(534,636,56,12,T);for(i=0;i<5;i++)s+=R(540+i*10,638,4,8,'#dbe6f0');
const d='M828 104V704Q828 726 806 726H698M698 736H90';
const cam='M828 104V704Q828 726 806 726H698V736H90';
s+=`<path d="${d}" fill="none" stroke="#fff" stroke-width="30"/><path d="${d}" fill="none" stroke="#0b1a2e" stroke-width="22"/><path d="${d}" fill="none" stroke="#134a78" stroke-width="16"/>`;
s+=R(664,730,68,12,'#3f9fd2');
s+=`<path d="M800 84h56l-16 26h-24z" fill="#fff"/>`+R(856,100,30,12,'#dbe6f0');
for(const y of[210,312,516])s+=R(808,y,40,8,'#dbe6f0',2);
s+=R(806,586,44,34,'#dbe6f0',3)+R(814,594,28,18,'#134a78');
s+=`<path d="M810 388l8 8-8 8M846 388l-8 8 8 8" stroke="#f2542d" stroke-width="7" fill="none"/>`;
s+=`<path class="p-ruta" d="${cam}" fill="none" stroke="none"/><path class="p-cable" d="${cam}" fill="none" stroke="#ffd23f" stroke-width="4"/><g class="p-ojo" transform="translate(828 396)"><circle r="26" fill="#fff" opacity=".28"/><circle r="13" fill="${T}" stroke="#fff" stroke-width="4"/><circle r="5" fill="#ffd23f"/></g>`;
const P=[[776,96],[776,396],[776,602],[698,836],[500,806]]; // embudo, bajada, registro, decantadora, dren
P.forEach((p,k)=>s+=`<g class="p-pt" data-k="${k}"><circle cx="${p[0]}" cy="${p[1]}" r="19"/><text x="${p[0]}" y="${p[1]+6}">${k+1}</text></g>`);
const html=fs.readFileSync('index.html','utf8');
const nuevo=html.replace(/(<svg class="p-corte"[^>]*>\s*<title[^>]*>.*?<\/title><desc[^>]*>.*?<\/desc>)[\s\S]*?<\/svg>/,(m,ini)=>ini+s+'</svg>');
if(nuevo===html&&!html.includes(s))throw new Error('No se encontró <svg class="p-corte"> en index.html');
fs.writeFileSync('index.html',nuevo);
console.log('Listo:',(s.length/1024).toFixed(1),'KB');
