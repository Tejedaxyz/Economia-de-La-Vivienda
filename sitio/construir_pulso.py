"""Construye «Pulso de la disciplina» (sitio/pulso.html y en/pulso.html) desde datos/pulso/.

    python sitio/construir_pulso.py          # usa datos/pulso/pulso.json y datos/pulso/tendencias.csv

El flujo de Pages corre antes datos/pulso/actualizar.py, así que el sitio publicado se renueva cada semana;
las páginas del repositorio son la foto de la última actualización registrada.
"""
from __future__ import annotations

import csv
import html
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos" / "pulso"

UNIDAD_METODO = {"hedonicos": "A5", "ventas_repetidas": "A1", "espacial": "A6", "aprendizaje_automatico": "A5",
                 "costo_uso": "A2", "credito": "B1", "causal": "A6"}
LATAM = {"MX", "BR", "AR", "CL", "CO", "PE", "UY", "EC", "BO", "PY", "VE", "CR", "PA", "GT", "HN", "SV", "NI", "DO", "CU", "PR", "JM", "TT"}

T = {
 "es": {
  "lang": "es", "title": "Pulso de la disciplina · Economía de la Vivienda MX·LatAm", "brand": "← Vivienda&nbsp;MX·LatAm",
  "other": "en/pulso.html", "other_lab": "EN", "other_title": "English version", "home": "./", "pre": "",
  "nav": [("investigacion", "Investigación"), ("regiones", "Regiones"), ("metodos", "Métodos"), ("adopcion", "Bancos centrales"), ("interes", "Interés público"), ("fichas", "Fichas")],
  "h1": "La economía de la vivienda en el mundo: investigación en expansión e índices oficiales en {n} economías",
  "lead": "Tres termómetros abiertos de qué tan relevante es el enfoque de este curso fuera del aula: lo que publica la investigación, lo que miden los bancos centrales y oficinas de estadística, y lo que busca la gente. Cada gráfica trae su ficha de medición.",
  "upd": "Datos de OpenAlex y del BIS al {f}; se actualizan cada semana al publicar el sitio. Interés de búsqueda: foto fija de Google Trends al 27 de diciembre de 2026.",
  "k1": "artículos sobre vivienda en {a}–{b}", "k1b": "{x} veces los de 2005–2009",
  "k2": "de la producción mundial tiene al menos un autor en América Latina ({a}–{b})",
  "k3": "economías publican un índice oficial de precios de vivienda que compila el BIS",
  "k4": "de {n} economías declaran un índice con ajuste de calidad (hedónico, ventas repetidas, SPAR o estratificación)",
  "s1h": "La investigación sobre vivienda crece más rápido que la economía en su conjunto",
  "s1p": "Artículos con términos de vivienda en el título o el resumen (en inglés, español y portugués), por año de publicación. A la derecha, el peso de la vivienda dentro del campo de economía: artículos de vivienda por cada mil artículos de economía, econometría y finanzas.",
  "c1": "Artículos por año", "c2": "Por cada mil artículos de economía",
  "s2h": "La conversación es global; América Latina pesa poco y Brasil lidera la región",
  "s2p": "Participaciones por región y país de las instituciones de los autores, {a}–{b}. Un artículo con coautores de dos regiones cuenta en ambas, así que las barras no suman el total de artículos.",
  "c3": "Participaciones por región", "c4": "América Latina por país",
  "s3h": "El aprendizaje automático, los diseños causales y la econometría espacial ganan terreno; los hedónicos siguen siendo la base",
  "s3p": "Proporción de los artículos de vivienda que mencionan cada método, 2005–2009 frente a {a}–{b}. La etiqueta indica la unidad del curso donde se aprende.",
  "c5": "% de los artículos de vivienda", "then": "2005–2009", "now": "{a}–{b}",
  "m": {"hedonicos": "Precios hedónicos", "ventas_repetidas": "Ventas repetidas", "espacial": "Econometría espacial", "aprendizaje_automatico": "Aprendizaje automático y valuación automática",
        "costo_uso": "Costo de uso", "credito": "Condiciones de crédito", "causal": "Diseños causales (DiD, RD, VI)"},
  "s4h": "Bancos centrales y oficinas de estadística miden precios de vivienda con los métodos del curso",
  "s4p": "El Banco de Pagos Internacionales (BIS) reúne índices oficiales de precios residenciales. Sus metadatos dicen quién compila cada serie y con qué método; una economía cuenta en un método si al menos una de sus series lo declara.",
  "c6": "Economías que declaran cada método", "c7": "Quién compila", "c8": "Variación anual real del precio de la vivienda, último trimestre disponible (%)",
  "mb": {"hedonico": "Hedónico", "ventas_repetidas": "Ventas repetidas", "spar": "SPAR (precio / avalúo)", "estratificacion": "Estratificación o ajuste de mezcla", "tasacion": "Basado en avalúos", "promedio": "Promedio, mediana u oferta"},
  "cmp": {"National Statistical Office": "Oficina nacional de estadística", "Central bank": "Banco central", "Private sector": "Sector privado", "General Government": "Gobierno", "IO(Eurostat)": "Organismo internacional (Eurostat)", "Public corporations": "Empresa pública"},
  "tbh": "América Latina en el BIS", "tb": ["Economía", "Métodos declarados", "Ajuste de calidad", "Compila"], "si": "Sí", "no": "No declarado",
  "s5h": "Las búsquedas sobre crisis y asequibilidad de la vivienda suben, aun descontando los cambios de medición",
  "s5p": "Interés de búsqueda mundial en Google, mensual, 2016–2026. Cada término está en su propia escala de 0 a 100 (100 = su mes de máximo interés), así que se comparan formas, no niveles entre términos. Las líneas punteadas marcan cambios de medición.",
  "brk": "Cambios de medición: Google mejoró su recolección en enero de 2022, y en agosto de 2025 los cinco términos saltan a la vez entre 2.5 y 8 veces. Un salto simultáneo en términos y lenguas distintos sugiere un cambio del sistema de medición, no solo de interés: compare dentro de cada tramo.",
  "fh": "Fichas de medición",
  "f": [
   ("Investigación", "OpenAlex (CC0), API pública. Búsqueda de frase en título o resumen: {q}. Campo de economía: OpenAlex field 20 (Economics, Econometrics and Finance), por tema principal. Años completos; el último año puede crecer mientras se indexa. Sesgo: OpenAlex indexa mejor revistas en inglés; los términos en español y portugués lo compensan solo en parte."),
   ("Regiones", "País de las instituciones de los autores (authorships.institutions.country_code), {a}–{b}. Cuenta participaciones, no artículos. Las regiones agrupan países según una clasificación propia del curso; «Otras» reúne países no asignados."),
   ("Métodos", "Artículos de vivienda que además mencionan cada método en título o resumen. Proporción = artículos con el método / artículos de vivienda del mismo periodo. Una mención no implica que el método sea central en el artículo."),
   ("Bancos centrales", "BIS, Residential property prices: selected (WS_SPP) y detailed (WS_DPP), archivos masivos. Métodos leídos del campo «Data compilation» de cada serie con reglas de texto públicas en datos/pulso/actualizar.py; {sd} economías no traen descripción. «Ajuste de calidad» también cuenta las series marcadas como «pure price». Variación real: serie seleccionada, último trimestre disponible por economía."),
   ("Interés público", "Google Trends, búsqueda web, todo el mundo, 1 de enero de 2016 a 27 de diciembre de 2026, resolución mensual; consulta individual por término. Trends no publica volúmenes sino un índice muestreado y normalizado; el último mes está incompleto. Foto fija descargada a mano: Trends no tiene una API pública abierta."),
  ],
  "src": "Datos y código: datos/pulso/ en el repositorio. Licencias: OpenAlex CC0; BIS con atribución; Google Trends según sus términos.",
  "back": "volver al curso",
 },
 "en": {
  "lang": "en", "title": "Pulse of the field · Housing Economics MX·LatAm", "brand": "← Housing&nbsp;MX·LatAm",
  "other": "../pulso.html", "other_lab": "ES", "other_title": "Versión en español", "home": "./", "pre": "../",
  "nav": [("investigacion", "Research"), ("regiones", "Regions"), ("metodos", "Methods"), ("adopcion", "Central banks"), ("interes", "Public interest"), ("fichas", "Measurement")],
  "h1": "Housing economics worldwide: expanding research and official indices in {n} economies",
  "lead": "Three open gauges of how relevant this course's approach is outside the classroom: what research publishes, what central banks and statistical offices measure, and what people search for. Every chart comes with its measurement sheet.",
  "upd": "OpenAlex and BIS data as of {f}; refreshed weekly when the site is published. Search interest: Google Trends snapshot as of 27 December 2026.",
  "k1": "housing papers in {a}–{b}", "k1b": "{x} times the 2005–2009 count",
  "k2": "of world output has at least one author in Latin America ({a}–{b})",
  "k3": "economies publish an official house price index compiled by the BIS",
  "k4": "of {n} economies report a quality-adjusted index (hedonic, repeat sales, SPAR or stratification)",
  "s1h": "Housing research is growing faster than economics as a whole",
  "s1p": "Papers with housing terms in the title or abstract (in English, Spanish and Portuguese), by publication year. On the right, housing's weight within economics: housing papers per thousand papers in economics, econometrics and finance.",
  "c1": "Papers per year", "c2": "Per thousand economics papers",
  "s2h": "The conversation is global; Latin America weighs little and Brazil leads the region",
  "s2p": "Participations by region and country of the authors' institutions, {a}–{b}. A paper with co-authors from two regions counts in both, so the bars do not add up to total papers.",
  "c3": "Participations by region", "c4": "Latin America by country",
  "s3h": "Machine learning, causal designs and spatial econometrics are gaining ground; hedonics remain the foundation",
  "s3p": "Share of housing papers mentioning each method, 2005–2009 versus {a}–{b}. The tag shows the course unit where it is taught.",
  "c5": "% of housing papers", "then": "2005–2009", "now": "{a}–{b}",
  "m": {"hedonicos": "Hedonic prices", "ventas_repetidas": "Repeat sales", "espacial": "Spatial econometrics", "aprendizaje_automatico": "Machine learning and automated valuation",
        "costo_uso": "User cost", "credito": "Credit conditions", "causal": "Causal designs (DiD, RD, IV)"},
  "s4h": "Central banks and statistical offices measure house prices with the course's methods",
  "s4p": "The Bank for International Settlements (BIS) collects official residential property price indices. Its metadata say who compiles each series and with which method; an economy counts for a method if at least one of its series reports it.",
  "c6": "Economies reporting each method", "c7": "Who compiles", "c8": "Real annual change in house prices, latest available quarter (%)",
  "mb": {"hedonico": "Hedonic", "ventas_repetidas": "Repeat sales", "spar": "SPAR (price / appraisal)", "estratificacion": "Stratification or mix adjustment", "tasacion": "Appraisal-based", "promedio": "Average, median or asking"},
  "cmp": {"National Statistical Office": "National statistical office", "Central bank": "Central bank", "Private sector": "Private sector", "General Government": "Government", "IO(Eurostat)": "International body (Eurostat)", "Public corporations": "Public corporation"},
  "tbh": "Latin America at the BIS", "tb": ["Economy", "Reported methods", "Quality adjustment", "Compiled by"], "si": "Yes", "no": "Not reported",
  "s5h": "Searches on the housing crisis and affordability are rising, even net of measurement changes",
  "s5p": "Worldwide Google search interest, monthly, 2016–2026. Each term is on its own 0–100 scale (100 = its peak month), so compare shapes, not levels across terms. Dotted lines mark measurement changes.",
  "brk": "Measurement changes: Google improved its data collection in January 2022, and in August 2025 all five terms jump at once by 2.5 to 8 times. A simultaneous jump across different terms and languages suggests a change in the measurement system, not only in interest: compare within each segment.",
  "fh": "Measurement sheets",
  "f": [
   ("Research", "OpenAlex (CC0), public API. Phrase search in title or abstract: {q}. Economics field: OpenAlex field 20 (Economics, Econometrics and Finance), by primary topic. Complete years; the latest year may still grow as it is indexed. Bias: OpenAlex covers English-language journals better; Spanish and Portuguese terms only partly offset this."),
   ("Regions", "Country of the authors' institutions (authorships.institutions.country_code), {a}–{b}. Counts participations, not papers. Regions group countries by the course's own classification; «Other» gathers unassigned countries."),
   ("Methods", "Housing papers that also mention each method in title or abstract. Share = papers with the method / housing papers in the same period. A mention does not mean the method is central to the paper."),
   ("Central banks", "BIS, Residential property prices: selected (WS_SPP) and detailed (WS_DPP), bulk files. Methods read from each series' «Data compilation» field with public text rules in datos/pulso/actualizar.py; {sd} economies have no description. «Quality adjustment» also counts series flagged as «pure price». Real change: selected series, latest available quarter per economy."),
   ("Public interest", "Google Trends, web search, worldwide, 1 January 2016 to 27 December 2026, monthly; one query per term. Trends publishes a sampled, normalised index, not volumes; the last month is incomplete. Snapshot downloaded by hand: Trends has no open public API."),
  ],
  "src": "Data and code: datos/pulso/ in the repository. Licences: OpenAlex CC0; BIS with attribution; Google Trends under its terms.",
  "back": "back to the course",
 }}

REG_EN = {"Europa": "Europe", "Asia oriental y Pacífico": "East Asia and Pacific", "Norteamérica": "North America", "América Latina y el Caribe": "Latin America and the Caribbean",
          "Medio Oriente y África": "Middle East and Africa", "Asia meridional": "South Asia", "Otras": "Other"}
PAIS_ES = {"Brazil": "Brasil", "Mexico": "México", "Peru": "Perú", "Dominican Republic": "República Dominicana", "Panama": "Panamá", "Puerto Rico": "Puerto Rico"}

CSS = r"""
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#1a1a19);--ink:light-dark(#111110,#eeeeea);--mute:light-dark(#55554f,#a9a9a2);--con:light-dark(#d8d8d4,#2c2c2a);--con2:light-dark(#ececea,#232322);--y:#ffe600;--line:light-dark(#111110,#eeeeea);--rule:light-dark(#c4c4bf,#3d3d3a);--g:light-dark(#8a8a84,#7a7a73)}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.58 "Hanken Grotesk",system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{line-height:1.05;letter-spacing:-.02em;text-wrap:balance;margin:0}
h2{font-size:clamp(26px,3.2vw,38px);font-weight:800;margin-bottom:12px}
h3{font-size:17px;font-weight:700;margin-bottom:6px}
a{color:inherit;text-underline-offset:3px}
.band{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px);padding-right:max(5vw,16px)}
.band+.band{border-top:1px solid var(--rule)}
.in{max-width:1240px;margin:0 auto}
.lead{max-width:76ch;color:var(--mute);font-size:17px;margin:0 0 20px}
.note{font-size:13.5px;color:var(--mute)}
.u{display:inline-block;font-size:12px;font-weight:800;border:1.5px solid var(--line);padding:0 5px;margin-left:6px;white-space:nowrap;text-decoration:none}
.nav{border-bottom:2px solid var(--line);background:var(--bg)}
.nav .in{display:flex;gap:20px;align-items:center;padding:12px max(5vw,16px);max-width:none}
.brand{font-weight:800;white-space:nowrap;flex-shrink:0;text-decoration:none}
.links{display:flex;gap:18px;overflow-x:auto;scrollbar-width:none;flex:1 1 auto}
.links a{text-decoration:none;white-space:nowrap;font-size:15px;padding:8px 0;flex-shrink:0}
.links a:hover{text-decoration:underline}
.lang{flex-shrink:0;font-weight:800;border:2px solid var(--line);padding:4px 10px;text-decoration:none;font-size:14px}
@media(min-width:901px){.nav{position:sticky;top:0;z-index:5}}
.hero{background:var(--con);border-bottom:2px solid var(--line)}
.hero h1{font-size:clamp(32px,4.2vw,52px);font-weight:800;max-width:22ch;margin-bottom:16px}
.hero p{max-width:70ch;font-size:17px;margin:0 0 10px}
.kf{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px 18px;margin-top:22px}
.kf div{border-top:2px solid var(--line);padding-top:8px}
.kf strong{display:block;font-size:clamp(30px,3.4vw,44px);font-weight:800;line-height:1;font-variant-numeric:tabular-nums}
.kf span{font-size:14px;display:block;margin-top:6px}
.kf .y strong{background:var(--y);color:#111;display:table;padding:0 6px}
@media(max-width:900px){.kf{grid-template-columns:repeat(2,minmax(0,1fr))}}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(18px,3vw,36px);align-items:start}
@media(max-width:860px){.two{grid-template-columns:minmax(0,1fr)}}
.ch{border:2px solid var(--line);background:var(--bg);padding:14px 14px 8px}
.ch svg{width:100%;display:block;overflow:visible}
.ch svg text{fill:var(--mute);font:12px "Hanken Grotesk",system-ui,sans-serif}
.ch svg .ax{stroke:var(--rule);stroke-width:1}
.ch svg .ln{fill:none;stroke:var(--ink);stroke-width:2.5}
.ch svg .br{fill:var(--ink)}
.ch svg .br2{fill:var(--g)}
.ch svg .hl{fill:var(--y);stroke:#111;stroke-width:1}
.ch svg .brk{stroke:var(--mute);stroke-dasharray:3 3}
.bars{display:grid;gap:7px}
.r{display:grid;grid-template-columns:minmax(0,13em) minmax(0,1fr) 4.2em;gap:10px;align-items:center;font-size:14px}
.r i{display:block;height:15px;background:var(--ink)}
.r i.g{background:var(--g);height:9px;margin-top:3px}
.r i.y{background:var(--y);border:1px solid #111}
.r em{font-style:normal;text-align:right;font-variant-numeric:tabular-nums;font-weight:700}
.r .bb{display:flex;flex-direction:column}
@media(max-width:520px){.r{grid-template-columns:minmax(0,8.5em) minmax(0,1fr) 3.6em}}
.leg{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;margin:4px 0 10px}
.leg i{display:inline-block;width:18px;height:10px;background:var(--ink);margin-right:6px;vertical-align:middle}
.leg i.g{background:var(--g);height:6px}
.leg i.y{background:var(--y);border:1px solid #111}
.sm{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17em),1fr));gap:14px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{text-align:left;padding:8px 10px 8px 0;border-bottom:1px solid var(--rule);vertical-align:top}
th{font-size:13px;color:var(--mute);font-weight:700}
dl.fi{display:grid;grid-template-columns:minmax(0,11em) minmax(0,1fr);gap:10px 18px;margin:0}
dl.fi dt{font-weight:800}
dl.fi dd{margin:0;font-size:14.5px}
@media(max-width:620px){dl.fi{grid-template-columns:minmax(0,1fr)}dl.fi dd{margin-bottom:8px}}
footer{border-top:2px solid var(--line)}
"""

JS = r"""
const $=id=>document.getElementById(id), NS='http://www.w3.org/2000/svg';
const fmt=(x,d=0)=>Number(x).toLocaleString(T.loc,{minimumFractionDigits:d,maximumFractionDigits:d});
const el=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
function line(svg,xs,ys,o={}){
 svg.innerHTML='';const W=svg.clientWidth||600,H=o.h||220,m={l:o.l||44,r:12,t:10,b:24};svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.style.height=H+'px';
 const x0=xs[0],x1=xs[xs.length-1],y1=o.max||Math.max(...ys)*1.08,X=v=>m.l+(v-x0)/(x1-x0)*(W-m.l-m.r),Y=v=>H-m.b-v/y1*(H-m.t-m.b);
 const tk=o.ticks||[0,y1/2,y1].map(v=>v);
 for(const t of tk){el('line',{x1:m.l,x2:W-m.r,y1:Y(t),y2:Y(t),class:'ax'},svg);el('text',{x:m.l-6,y:Y(t)+4,'text-anchor':'end'},svg).textContent=fmt(t,o.dec||0)}
 for(const b of (o.breaks||[])){el('line',{x1:X(b),x2:X(b),y1:m.t,y2:H-m.b,class:'brk'},svg)}
 const lab=o.xlab||(v=>v);const step=o.xstep||5;
 xs.forEach((v,i)=>{if(o.xticks?o.xticks.includes(v):(i%step===0||i===xs.length-1)){el('text',{x:X(v),y:H-6,'text-anchor':'middle'},svg).textContent=lab(v)}});
 el('path',{d:ys.map((v,i)=>(i?'L':'M')+X(xs[i]).toFixed(1)+','+Y(v).toFixed(1)).join(''),class:'ln'},svg);
 if(o.last){const i=ys.length-1;el('circle',{cx:X(xs[i]),cy:Y(ys[i]),r:4,class:'hl'},svg)}
}
function bars(box,rows,o={}){
 const mx=Math.max(...rows.map(r=>Math.max(r.v,r.v2||0)))||1;
 box.innerHTML=rows.map(r=>`<div class="r"><span>${r.l}${r.u?`<a class="u" href="${T.pre}diapositivas/${r.u}/${r.u}.html">${r.u}</a>`:''}</span><span class="bb">${r.v2!==undefined?`<i class="g" style="width:${100*r.v2/mx}%"></i>`:''}<i class="${r.y?'y':''}" style="width:${100*r.v/mx}%"></i></span><em>${o.pct?fmt(r.v,1)+'%':fmt(r.v,o.dec||0)}</em></div>`).join('');
}
function hbars(svg,rows){
 svg.innerHTML='';const W=svg.clientWidth||600,bh=13,gap=4,m={l:W<520?92:132,r:44,t:6,b:22},H=m.t+m.b+rows.length*(bh+gap);svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.style.height=H+'px';
 const lo=Math.min(0,...rows.map(r=>r.v)),hi=Math.max(0,...rows.map(r=>r.v)),X=v=>m.l+(v-lo)/(hi-lo)*(W-m.l-m.r);
 for(const t of [Math.ceil(lo/5)*5,0,Math.floor(hi/5)*5])el('line',{x1:X(t),x2:X(t),y1:m.t,y2:H-m.b,class:'ax'},svg),el('text',{x:X(t),y:H-6,'text-anchor':'middle'},svg).textContent=fmt(t);
 rows.forEach((r,i)=>{const y=m.t+i*(bh+gap);el('text',{x:m.l-6,y:y+bh-2,'text-anchor':'end'},svg).textContent=r.l;
  el('rect',{x:Math.min(X(0),X(r.v)),y,width:Math.abs(X(r.v)-X(0)),height:bh,class:r.y?'hl':'br'},svg);
  el('text',{x:r.v<0?X(0)+4:X(r.v)+4,y:y+bh-2,'text-anchor':'start'},svg).textContent=fmt(r.v,1)});
}
function draw(){
 const S=D.oa.serie,xs=S.map(s=>s.anio);
 line($('g1'),xs,S.map(s=>s.vivienda),{last:1});
 line($('g2'),xs,S.map(s=>s.econ?1000*s.vivienda_econ/s.econ:0),{dec:1,last:1});
 const tm=D.tr.mes.map((m,i)=>i),lab=i=>D.tr.mes[i].slice(0,4);
 document.querySelectorAll('svg[data-tr]').forEach(s=>line(s,tm,D.tr.v[s.dataset.tr],{h:150,max:100,ticks:[0,50,100],xticks:[0,48,96,131],xlab:lab,breaks:[72,115],l:30}));
 hbars($('g8'),D.bis.spp);
}
bars($('reg'),D.reg);bars($('lat'),D.lat);bars($('met'),D.met,{pct:1});bars($('bm'),D.bm);bars($('cmp'),D.cmp);
draw();let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(draw,120)});
"""


def num(x, L, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "\u202f") if L == "es" else s


def cargar():
    d = json.loads((DATOS / "pulso.json").read_text(encoding="utf-8"))
    with (DATOS / "tendencias.csv").open(encoding="utf-8") as f:
        filas = list(csv.reader(f))
    tr = {"mes": [r[0] for r in filas[1:]], "terminos": filas[0][1:],
          "v": {t: [int(r[i + 1]) for r in filas[1:]] for i, t in enumerate(filas[0][1:])}}
    return d, tr


def pagina(d: dict, tr: dict, L: str) -> str:
    t = T[L]; e = html.escape
    oa, b = d["openalex"], d["bis"]
    a0, a1 = oa["ventana"]
    base = oa["base_metodos"]
    total_part = sum(oa["regiones"].values())
    latam_part = oa["regiones"].get("América Latina y el Caribe", 0)
    latam_works = sum(s["latam"] for s in oa["serie"] if a0 <= s["anio"] <= a1)
    pct_latam = 100 * latam_works / oa["obras_ventana"]
    crec = oa["obras_ventana"] / base["antes"]
    reg = [{"l": (REG_EN.get(k, k) if L == "en" else k), "v": v, "y": k == "América Latina y el Caribe"} for k, v in oa["regiones"].items()]
    lat = [{"l": (PAIS_ES.get(p["nombre"], p["nombre"]) if L == "es" else p["nombre"]), "v": p["n"], "y": p["pais"] == "MX"} for p in oa["latam_paises"][:10]]
    met = sorted([{"l": t["m"][k], "u": UNIDAD_METODO[k], "v": round(100 * m["ahora"] / base["ahora"], 2), "v2": round(100 * m["antes"] / base["antes"], 2)}
                  for k, m in oa["metodos"].items()], key=lambda r: -r["v"])
    bm = sorted([{"l": t["mb"][k], "v": v} for k, v in b["metodos_cuenta"].items()], key=lambda r: -r["v"])
    cmp_ = [{"l": t["cmp"].get(k, k), "v": v} for k, v in b["compiladores"].items()]
    nombres_es = {"Mexico": "México", "Brazil": "Brasil", "Peru": "Perú", "United States": "Estados Unidos", "United Kingdom": "Reino Unido",
                  "Germany": "Alemania", "Spain": "España", "Japan": "Japón", "Canada": "Canadá", "Türkiye": "Turquía", "Russia": "Rusia",
                  "Philippines": "Filipinas", "South Africa": "Sudáfrica", "Korea": "Corea", "Netherlands": "Países Bajos", "France": "Francia", "Italy": "Italia",
                  "New Zealand": "Nueva Zelanda", "Luxembourg": "Luxemburgo", "Finland": "Finlandia", "Iceland": "Islandia", "Belgium": "Bélgica", "Malaysia": "Malasia", "Morocco": "Marruecos", "Norway": "Noruega", "Greece": "Grecia", "Singapore": "Singapur", "Thailand": "Tailandia", "Ireland": "Irlanda", "Romania": "Rumania", "Serbia": "Serbia", "Poland": "Polonia", "Switzerland": "Suiza", "Sweden": "Suecia", "Slovenia": "Eslovenia", "Cyprus": "Chipre", "Latvia": "Letonia", "Czechia": "Chequia", "Slovakia": "Eslovaquia", "Croatia": "Croacia", "North Macedonia": "Macedonia del Norte", "Denmark": "Dinamarca", "Hungary": "Hungría", "Hong Kong SAR": "Hong Kong", "Lithuania": "Lituania", "Estonia": "Estonia", "Austria": "Austria", "China": "China", "India": "India", "Indonesia": "Indonesia", "Israel": "Israel", "Australia": "Australia", "Malta": "Malta", "Bulgaria": "Bulgaria", "Portugal": "Portugal"}
    spp = [{"l": (nombres_es.get(x["nombre"], x["nombre"]) if L == "es" else x["nombre"]), "v": x["real_anual"], "y": x["pais"] in LATAM} for x in b["economias_spp"]]
    datos = {"oa": {"serie": oa["serie"]}, "reg": reg, "lat": lat, "met": met, "bm": bm, "cmp": cmp_, "bis": {"spp": spp}, "tr": tr}
    nombres_tr = {"housing crisis": "housing crisis", "housing affordability": "housing affordability", "house prices": "house prices",
                  "crisis de vivienda": "crisis de vivienda", "precio de la vivienda": "precio de la vivienda"}
    filas_lat = [x for x in b["tabla"] if x["pais"] in LATAM]
    tabla = "".join(
        f"<tr><td>{e(nombres_es.get(x['nombre'], x['nombre']) if L == 'es' else x['nombre'])}</td>"
        f"<td>{e(', '.join(t['mb'][m] for m in x['metodos']) or t['no'])}</td>"
        f"<td>{t['si'] if x['ajuste_calidad'] else '—'}</td>"
        f"<td>{e(', '.join(t['cmp'].get(c, c) for c in x['compiladores']))}</td></tr>" for x in filas_lat)
    nav = "".join(f'<a href="#{i}">{e(n)}</a>' for i, n in t["nav"])
    fichas = "".join(f"<dt>{e(k)}</dt><dd>{e(v.format(q=oa['consulta'], a=a0, b=a1, sd=b['n_dpp'] - b['con_descripcion']))}</dd>" for k, v in t["f"])
    trs = "".join(f'<div class="ch"><h3>{e(nombres_tr[k])}</h3><svg data-tr="{e(k)}" role="img" aria-label="Google Trends: {e(k)}"></svg></div>' for k in tr["terminos"])
    loc = "es-MX" if L == "es" else "en-US"
    js_data = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    js_t = json.dumps({"loc": loc, "pre": t["pre"]})
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t['title'])}</title>
<link rel="alternate" hreflang="es" href="https://tejedaxyz.github.io/Economia-de-La-Vivienda/pulso.html">
<link rel="alternate" hreflang="en" href="https://tejedaxyz.github.io/Economia-de-La-Vivienda/en/pulso.html">
<meta name="description" content="{e(t['lead'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<nav class="nav"><div class="in"><a class="brand" href="{t['home']}">{t['brand']}</a><div class="links">{nav}</div><a href="{t['other']}" class="lang" title="{e(t['other_title'])}">{t['other_lab']}</a></div></nav>
<header class="band hero"><div class="in">
<h1>{e(t['h1'].format(n=b['n_spp']))}</h1>
<p>{e(t['lead'])}</p>
<p class="note">{e(t['upd'].format(f=d['actualizado']))}</p>
<div class="kf">
<div><strong>{num(oa['obras_ventana'], L)}</strong><span>{e(t['k1'].format(a=a0, b=a1))}; {e(t['k1b'].format(x=num(crec, L, 1)))}</span></div>
<div class="y"><strong>{num(pct_latam, L, 1)}%</strong><span>{e(t['k2'].format(a=a0, b=a1))}</span></div>
<div><strong>{b['n_spp']}</strong><span>{e(t['k3'])}</span></div>
<div><strong>{b['con_ajuste_calidad']}</strong><span>{e(t['k4'].format(n=b['n_dpp']))}</span></div>
</div>
</div></header>
<section class="band" id="investigacion"><div class="in">
<h2>{e(t['s1h'])}</h2><p class="lead">{e(t['s1p'])}</p>
<div class="two"><div class="ch"><h3>{e(t['c1'])}</h3><svg id="g1" role="img" aria-label="{e(t['c1'])}"></svg></div>
<div class="ch"><h3>{e(t['c2'])}</h3><svg id="g2" role="img" aria-label="{e(t['c2'])}"></svg></div></div>
</div></section>
<section class="band" id="regiones"><div class="in">
<h2>{e(t['s2h'])}</h2><p class="lead">{e(t['s2p'].format(a=a0, b=a1))}</p>
<div class="two"><div class="ch"><h3>{e(t['c3'])}</h3><div class="bars" id="reg"></div></div>
<div class="ch"><h3>{e(t['c4'])}</h3><div class="bars" id="lat"></div></div></div>
</div></section>
<section class="band" id="metodos"><div class="in">
<h2>{e(t['s3h'])}</h2><p class="lead">{e(t['s3p'].format(a=a0, b=a1))}</p>
<div class="ch"><h3>{e(t['c5'])}</h3><div class="leg"><span><i class="g"></i>{e(t['then'])}</span><span><i></i>{e(t['now'].format(a=a0, b=a1))}</span></div><div class="bars" id="met"></div></div>
</div></section>
<section class="band" id="adopcion"><div class="in">
<h2>{e(t['s4h'])}</h2><p class="lead">{e(t['s4p'])}</p>
<div class="two"><div class="ch"><h3>{e(t['c6'])}</h3><div class="bars" id="bm"></div></div>
<div class="ch"><h3>{e(t['c7'])}</h3><div class="bars" id="cmp"></div></div></div>
<div class="ch" style="margin-top:18px"><h3>{e(t['c8'])}</h3><div class="leg"><span><i class="y"></i>{'América Latina' if L == 'es' else 'Latin America'}</span></div><svg id="g8" role="img" aria-label="{e(t['c8'])}"></svg></div>
<h3 style="margin-top:24px">{e(t['tbh'])}</h3>
<div style="overflow-x:auto"><table><thead><tr>{''.join(f'<th>{e(h)}</th>' for h in t['tb'])}</tr></thead><tbody>{tabla}</tbody></table></div>
</div></section>
<section class="band" id="interes"><div class="in">
<h2>{e(t['s5h'])}</h2><p class="lead">{e(t['s5p'])}</p>
<div class="sm">{trs}</div>
<p class="note" style="margin-top:12px">{e(t['brk'])}</p>
</div></section>
<section class="band" id="fichas"><div class="in">
<h2>{e(t['fh'])}</h2><dl class="fi">{fichas}</dl>
<p class="note" style="margin-top:16px">{e(t['src'])} <a href="https://github.com/Tejedaxyz/Economia-de-La-Vivienda/tree/main/datos/pulso">datos/pulso</a> · <a href="{t['home']}">{e(t['back'])}</a></p>
</div></section>
<footer class="band"><div class="in note">{'Pulso de la disciplina' if L == 'es' else 'Pulse of the field'} · CC BY 4.0 · sitio/construir_pulso.py</div></footer>
<script>
const D={js_data};
const T={js_t};
{JS}</script>
</body>
</html>
"""


def main() -> int:
    d, tr = cargar()
    for L, ruta in (("es", RAIZ / "sitio/pulso.html"), ("en", RAIZ / "en/pulso.html")):
        ruta.write_text(pagina(d, tr, L), encoding="utf-8")
    print("Escrito: sitio/pulso.html, en/pulso.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
