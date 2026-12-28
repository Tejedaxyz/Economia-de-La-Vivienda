"""Valida el banco de práctica y genera sus salidas.

    python evaluacion/construir.py                       # valida y escribe sitio/practica.html y en/practica.html,
                                                          # y el examen de posicionamiento (sitio/nivel.html, en/nivel.html)
    python evaluacion/construir.py --qti salida/          # además, paquetes QTI 1.2 para Canvas (uno por unidad e idioma)
    python evaluacion/construir.py --inventario RUTA.yaml --qti salida/
                                                          # el inventario conceptual (privado) a QTI, sin retroalimentación

El inventario conceptual no vive en este repositorio público: si los estudiantes lo vieran antes de la
prueba inicial, la ganancia de aprendizaje medida no serviría. Se pasa su ruta con --inventario.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import itertools
import json
import sys
import uuid
import zipfile
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
DIR = RAIZ / "evaluacion"
UNIDADES = ("A1", "A2", "A3")
IDIOMAS = ("es", "en")
SITIO = "https://tejedaxyz.github.io/Economia-de-La-Vivienda/"


# ---------------------------------------------------------------- carga y validación
def cargar_catalogos():
    obj = yaml.safe_load((DIR / "objetivos.yaml").read_text(encoding="utf-8"))
    err = yaml.safe_load((DIR / "errores.yaml").read_text(encoding="utf-8"))
    anc = yaml.safe_load((DIR / "anclas.yaml").read_text(encoding="utf-8"))
    return obj, err, anc


def cargar_banco() -> list[dict]:
    items = []
    for u in UNIDADES:
        for it in yaml.safe_load((DIR / f"banco_{u}.yaml").read_text(encoding="utf-8")):
            it["unidad"] = u
            items.append(it)
    return items


def validar(items: list[dict], obj: dict, err: dict, anc: dict | None = None, inventario: bool = False) -> list[str]:
    """Devuelve la lista de problemas; vacía si el banco está bien."""
    p, vistos = [], set()
    for it in items:
        i = it.get("id", "?")
        if i in vistos:
            p.append(f"{i}: id repetido")
        vistos.add(i)
        if it.get("objetivo") not in obj:
            p.append(f"{i}: objetivo desconocido {it.get('objetivo')}")
        for L in IDIOMAS:
            if not str(it.get("enunciado", {}).get(L, "")).strip():
                p.append(f"{i}: falta el enunciado en {L}")
        ops = it.get("opciones", [])
        if len(ops) != 4:
            p.append(f"{i}: debe tener 4 opciones, tiene {len(ops)}")
        if sum(bool(o.get("correcta")) for o in ops) != 1:
            p.append(f"{i}: debe tener exactamente una opción correcta")
        textos = set()
        for k, o in enumerate(ops):
            for L in IDIOMAS:
                if not str(o.get(L, "")).strip():
                    p.append(f"{i}: opción {k + 1} sin texto en {L}")
            if o.get("es") in textos:
                p.append(f"{i}: opción {k + 1} repetida")
            textos.add(o.get("es"))
            if not o.get("correcta") and o.get("error") not in err:
                p.append(f"{i}: opción {k + 1} sin código de error válido ({o.get('error')})")
            if not inventario:
                for L in IDIOMAS:
                    if not str(o.get("retro", {}).get(L, "")).strip():
                        p.append(f"{i}: opción {k + 1} sin retroalimentación en {L}")
        if not inventario:
            r = it.get("ref", {})
            if r.get("unidad") not in UNIDADES:
                p.append(f"{i}: referencia sin unidad válida")
            for L in IDIOMAS:
                if anc is not None and r.get(L) not in anc.get(L, {}).get(r.get("unidad"), {}):
                    p.append(f"{i}: la diapositiva «{r.get(L)}» ({L}) no está en evaluacion/anclas.yaml")
    return p


def orden_entrega(it: dict) -> dict:
    """Copia del reactivo con las opciones en el orden en que se entregan en Canvas.

    En los YAML la respuesta correcta va primero, por comodidad de quien escribe. Para entregar, se
    coloca en una posición determinista: en cada bloque de cuatro reactivos consecutivos (por número de
    id) la correcta ocupa cada posición A–D exactamente una vez, en un orden barajado por bloque, de modo
    que no hay sesgo de posición ni un patrón fácil de adivinar. Los distractores conservan su orden
    relativo. analizar_inventario.py usa esta misma función para leer las letras.
    """
    ops = list(it["opciones"])
    j = [bool(o.get("correcta")) for o in ops].index(True)
    correcta = ops.pop(j)
    prefijo, _, num = it["id"].rpartition("-")
    n = int(num) - 1
    perms = list(itertools.permutations(range(4)))
    semilla = int(hashlib.sha1(f"{prefijo}:{n // 4}".encode()).hexdigest(), 16)
    ops.insert(perms[semilla % len(perms)][n % 4], correcta)
    return {**it, "opciones": ops}


# ---------------------------------------------------------------- página de práctica
def datos_pagina(items, obj, err, anc, L):
    sal = []
    for it in items:
        r = it["ref"]
        url = f"diapositivas/{r['unidad']}/{r['unidad']}.html#/{anc[L][r['unidad']][r[L]]}"
        anexo = f"documentos/anexo-matematico.html#{r['anexo']}" if r.get("anexo") else None
        sal.append({
            "id": it["id"], "u": it["unidad"], "o": it["objetivo"],
            "q": it["enunciado"][L],
            "ops": [{"t": o[L], "ok": bool(o.get("correcta")), "e": o.get("error"), "f": o["retro"][L]} for o in it["opciones"]],
            "ref": {"t": r[L], "url": url, "anexo": anexo},
        })
    return {
        "items": sal,
        "obj": {k: v[L] for k, v in obj.items() if k.split(".")[0] in UNIDADES},
        "err": {k: v[L] for k, v in err.items()},
    }


TXT = {
    "es": dict(
        lang="es", title="Práctica · Economía de la Vivienda MX·LatAm", brand="← Vivienda&nbsp;MX·LatAm", other="en/practica.html", other_lab="EN",
        other_lang="en", other_title="English version",
        h1="Practica con retroalimentación inmediata", lead="Preguntas de opción múltiple sobre las unidades A1, A2 y A3. Cada respuesta equivocada nombra el error conceptual que encarna y te lleva a la diapositiva donde está la idea. Practicar recordando, no releyendo, es lo que mejor fija lo aprendido.",
        privacy="Tu avance se guarda solo en este navegador. No se envía a ningún lado ni cuenta para la calificación.",
        unit="Unidad", all="Todas", objective="Objetivo", all_obj="Todos los objetivos", start="Empezar", review="Repasar las que fallé", reset="Borrar mi avance",
        q="Pregunta", of="de", next="Siguiente", finish="Ver resumen", correct="Correcto.", wrong="No es correcta.", misconc="Error conceptual",
        revisit="Repasa", slide="diapositiva", annex="anexo matemático", summary="Resumen", score="Aciertos", by_obj="Por objetivo",
        misconc_seen="Errores conceptuales que aparecieron", none_err="Ninguno. Pasa a la siguiente unidad o repasa con otro orden.", again="Otra ronda",
        empty="No hay preguntas falladas guardadas en este navegador.", tutor="¿Atorado con una idea? El tutor socrático del curso, en GitHub Copilot, te guía con preguntas.",
        tutor_link="https://github.com/Tejedaxyz/Economia-de-La-Vivienda/blob/main/TUTOR.md", tutor_lab="Cómo usar el tutor",
        keys="Atajos: 1–4 para responder, Enter para seguir.", stats="preguntas", foot="Banco de práctica · CC BY 4.0 · se genera desde <code>evaluacion/</code> en el repositorio.",
        progress="Tu avance", seen="vistas", mastered="dominadas", qo="«", qc="»"),
    "en": dict(
        lang="en", title="Practice · Housing Economics MX·LatAm", brand="← Housing&nbsp;MX·LatAm", other="../practica.html", other_lab="ES",
        other_lang="es", other_title="Versión en español",
        h1="Practice with immediate feedback", lead="Multiple-choice questions on units A1, A2 and A3. Every wrong answer names the misconception behind it and takes you to the slide where the idea lives. Practicing by recalling, not rereading, is what makes learning stick.",
        privacy="Your progress is stored only in this browser. It is not sent anywhere and does not count toward your grade.",
        unit="Unit", all="All", objective="Objective", all_obj="All objectives", start="Start", review="Review the ones I missed", reset="Clear my progress",
        q="Question", of="of", next="Next", finish="See summary", correct="Correct.", wrong="Not quite.", misconc="Misconception",
        revisit="Review", slide="slide", annex="mathematical appendix", summary="Summary", score="Correct", by_obj="By objective",
        misconc_seen="Misconceptions that came up", none_err="None. Move on to the next unit or review in a different order.", again="Another round",
        empty="There are no missed questions saved in this browser.", tutor="Stuck on an idea? The course's Socratic tutor, in GitHub Copilot, guides you with questions.",
        tutor_link="https://github.com/Tejedaxyz/Economia-de-La-Vivienda/blob/main/TUTOR.md#course-socratic-tutor-github-copilot", tutor_lab="How to use the tutor",
        keys="Shortcuts: 1–4 to answer, Enter to continue.", stats="questions", foot="Practice bank · CC BY 4.0 · generated from <code>evaluacion/</code> in the repository.",
        progress="Your progress", seen="seen", mastered="mastered", qo="“", qc="”"),
}

PLANTILLA = r"""<!DOCTYPE html>
<html lang="__lang__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__title__</title>
<link rel="alternate" hreflang="es" href="__sitio__practica.html">
<link rel="alternate" hreflang="en" href="__sitio__en/practica.html">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#1a1a19);--ink:light-dark(#111110,#eeeeea);--mute:light-dark(#55554f,#a9a9a2);--con:light-dark(#d8d8d4,#2c2c2a);--con2:light-dark(#ececea,#232322);--y:#ffe600;--line:light-dark(#111110,#eeeeea);--rule:light-dark(#c4c4bf,#3d3d3a);--ok:light-dark(#1d6b3a,#7fd39a);--no:light-dark(#9b1c1c,#ff9b9b)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.55 "Hanken Grotesk",system-ui,sans-serif}
h1,h2,h3{line-height:1.08;letter-spacing:-.02em;margin:0;text-wrap:balance}
a{color:inherit;text-underline-offset:3px}
button,select{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--y);outline-offset:2px}
.in{max-width:900px;margin:0 auto;padding:0 max(4vw,16px)}
.nav{border-bottom:2px solid var(--line)}
.nav .in{display:flex;align-items:center;gap:16px;padding-top:12px;padding-bottom:12px;max-width:1240px}
.brand{font-weight:800;text-decoration:none;flex:1}
.lang{font-weight:800;border:2px solid var(--line);padding:4px 10px;text-decoration:none;font-size:14px}
.hero{background:var(--con);border-bottom:2px solid var(--line);padding:clamp(26px,4vw,48px) 0}
.hero h1{font-size:clamp(32px,4.4vw,50px);font-weight:800;margin-bottom:12px;max-width:20ch}
.hero p{margin:0 0 10px;max-width:66ch}
.note{font-size:14px;color:var(--mute)}
.hero .note{color:inherit;opacity:.8}
.ctl{display:grid;gap:14px;padding:22px 0;border-bottom:1px solid var(--rule)}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.row>span{font-size:14px;color:var(--mute);margin-right:4px;min-width:5.5em}
.chip{min-height:44px;padding:0 14px;border:2px solid var(--line);background:var(--bg);cursor:pointer;font-weight:700;font-size:15px}
.chip[aria-pressed=true]{background:var(--ink);color:var(--bg)}
select{min-height:44px;border:2px solid var(--line);background:var(--bg);padding:0 10px;max-width:100%}
.act{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.btn{min-height:46px;padding:0 18px;border:2px solid var(--line);background:var(--bg);cursor:pointer;font-weight:800}
.btn.p{background:var(--ink);color:var(--bg)}
.btn.y{background:var(--y);color:#111;border-color:#111}
.link{background:none;border:0;padding:0;text-decoration:underline;cursor:pointer;color:var(--mute);font-size:14px;min-height:32px}
.prog{font-size:14px;color:var(--mute)}
.prog b{color:var(--ink)}
.card{border:2px solid var(--line);margin:24px 0;background:var(--bg)}
.card .top{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:10px 16px;background:var(--con2);font-size:14px}
.tag{display:inline-block;font-weight:800;border:1.5px solid var(--line);padding:0 6px;margin-right:6px}
.bar{height:6px;background:var(--con2);border-top:2px solid var(--line);border-bottom:2px solid var(--line)}
.bar i{display:block;height:100%;background:var(--y);transition:width .25s}
.q{padding:18px 16px 6px}
.q h2{font-size:clamp(19px,2.2vw,23px);font-weight:700;line-height:1.3}
.obj{font-size:14px;color:var(--mute);margin-top:8px}
.ops{display:grid;gap:10px;padding:14px 16px 16px;margin:0;list-style:none}
.op{display:grid;grid-template-columns:2em minmax(0,1fr);gap:10px;align-items:start;width:100%;text-align:left;border:2px solid var(--line);background:var(--bg);padding:12px;cursor:pointer;font-size:16px;line-height:1.4}
.op .k{font-weight:800;border:1.5px solid var(--line);text-align:center;line-height:1.5}
.op:hover:not(:disabled){background:var(--con2)}
.op:disabled{cursor:default}
.op.ok{border-color:var(--ok);box-shadow:inset 6px 0 0 var(--ok)}
.op.no{border-color:var(--no);box-shadow:inset 6px 0 0 var(--no)}
.op.dim{opacity:.55}
.fb{border-top:2px solid var(--line);padding:16px;display:grid;gap:10px}
.fb .v{font-weight:800;font-size:18px}
.fb .v.ok{color:var(--ok)}.fb .v.no{color:var(--no)}
.fb p{margin:0}
.mc{background:var(--y);color:#111;padding:8px 10px;border:2px solid #111;font-size:15px}
.mc b{display:block;font-size:12.5px;text-transform:uppercase;letter-spacing:.04em}
.refs{font-size:15px}
.nx{display:flex;justify-content:flex-end;padding:0 16px 16px}
.sum{margin:24px 0}
.sum h2{font-size:clamp(26px,3vw,34px);font-weight:800;margin-bottom:6px}
.big{font-size:clamp(40px,6vw,64px);font-weight:800;line-height:1;font-variant-numeric:tabular-nums;margin:6px 0 10px}
.big small{font-size:.4em;font-weight:700;color:var(--mute)}
table{width:100%;border-collapse:collapse;font-size:15px;margin:10px 0 18px}
th{text-align:left;border-bottom:2px solid var(--line);padding:6px 8px 6px 0;font-size:14px}
td{border-bottom:1px solid var(--rule);padding:7px 8px 7px 0;vertical-align:top}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.meter{display:inline-block;width:80px;height:10px;border:1px solid var(--line);vertical-align:middle;margin-left:6px}
.meter i{display:block;height:100%;background:var(--ink)}
.tut{border:2px solid var(--line);padding:14px 16px;margin:28px 0;background:var(--con2)}
footer{border-top:2px solid var(--line);margin-top:36px;padding:18px 0 28px}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
@media(max-width:520px){.row>span{min-width:100%}.op{font-size:15px}}
</style>
</head>
<body>
<nav class="nav"><div class="in"><a class="brand" href="./">__brand__</a><a class="lang" href="__other__" hreflang="__other_lang__" lang="__other_lang__" title="__other_title__">__other_lab__</a></div></nav>
<header class="hero"><div class="in">
<h1>__h1__</h1>
<p>__lead__</p>
<p class="note">__privacy__</p>
</div></header>
<main class="in">
<section class="ctl" aria-label="__start__">
<div class="row" role="group" aria-label="__unit__" id="units"><span>__unit__</span></div>
<div class="row"><span><label for="obj">__objective__</label></span><select id="obj"></select></div>
<div class="act"><button class="btn p" id="go" type="button">__start__</button><button class="btn" id="rev" type="button">__review__</button>
<span class="prog" id="prog" aria-live="polite"></span></div>
<p class="note" style="margin:0">__keys__ <button class="link" id="reset" type="button">__reset__</button></p>
</section>
<div id="stage" aria-live="polite"></div>
<aside class="tut"><p style="margin:0">__tutor__ <a href="__tutor_link__">__tutor_lab__</a>.</p></aside>
</main>
<footer><div class="in note">__foot__</div></footer>
<script>
const D=__datos__;
const T=__txt__;
{
const $=id=>document.getElementById(id);
const ev=(n,t)=>{try{window.vivEvento&&window.vivEvento(n,t)}catch(e){}};  // métricas anónimas: sitio/medios/analitica.js
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KEY='vivienda-practica-v1';
let mem={};try{mem=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){mem={}}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(mem))}catch(e){}};
let unit='', ronda=[], k=0, res=[];
const U=['','A1','A2','A3'];
$('units').insertAdjacentHTML('beforeend',U.map(u=>`<button type="button" class="chip" data-u="${u}" aria-pressed="${u===unit}">${u||T.all}</button>`).join(''));
function fillObj(){const o=$('obj');o.innerHTML=`<option value="">${esc(T.all_obj)}</option>`+Object.entries(D.obj).filter(([c])=>!unit||c.startsWith(unit)).map(([c,t])=>`<option value="${c}">${c} · ${esc(t)}</option>`).join('')}
$('units').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;unit=b.dataset.u;$('units').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));fillObj()});
fillObj();
function prog(){const n=D.items.length,seen=D.items.filter(i=>mem[i.id]).length,dom=D.items.filter(i=>mem[i.id]&&mem[i.id].last===1).length;
$('prog').innerHTML=`${esc(T.progress)}: <b>${seen}</b>/${n} ${esc(T.seen)} · <b>${dom}</b> ${esc(T.mastered)}`}
prog();
const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
function start(soloFallas){
 const o=$('obj').value;
 let pool=D.items.filter(i=>(!unit||i.u===unit)&&(!o||i.o===o));
 if(soloFallas)pool=pool.filter(i=>mem[i.id]&&mem[i.id].last===0);
 if(!pool.length){$('stage').innerHTML=`<p class="card" style="padding:16px">${esc(T.empty)}</p>`;return}
 ronda=shuffle(pool).map(i=>({...i,ops:shuffle(i.ops)}));k=0;res=[];show();
 ev((soloFallas?'practica/repaso/':'practica/ronda/')+(unit||'todas'));
}
$('go').addEventListener('click',()=>start(false));$('rev').addEventListener('click',()=>start(true));
$('reset').addEventListener('click',()=>{mem={};save();prog()});
function show(){
 const it=ronda[k];
 $('stage').innerHTML=`<article class="card">
 <div class="top"><span><span class="tag">${it.u}</span>${esc(T.q)} ${k+1} ${esc(T.of)} ${ronda.length}</span><span>${it.id}</span></div>
 <div class="bar"><i style="width:${100*k/ronda.length}%"></i></div>
 <div class="q"><h2>${esc(it.q)}</h2><p class="obj">${it.o} · ${esc(D.obj[it.o])}</p></div>
 <ul class="ops">${it.ops.map((o,j)=>`<li><button type="button" class="op" data-j="${j}"><span class="k">${j+1}</span><span>${esc(o.t)}</span></button></li>`).join('')}</ul>
 <div id="fb"></div></article>`;
 $('stage').querySelectorAll('.op').forEach(b=>b.addEventListener('click',()=>answer(+b.dataset.j)));
 const f=$('stage').querySelector('.op');if(f)f.focus({preventScroll:true});
 $('stage').scrollIntoView({block:'nearest'});
}
function answer(j){
 const it=ronda[k];if(res[k]!==undefined)return;
 const o=it.ops[j],ok=o.ok,c=it.ops.find(x=>x.ok);res[k]={ok,e:o.e,it};
 if(!ok)ev('practica/fallo/'+it.id);
 const m=mem[it.id]||{n:0,b:0};m.n++;if(ok)m.b++;m.last=ok?1:0;mem[it.id]=m;save();prog();
 $('stage').querySelectorAll('.op').forEach((b,i)=>{b.disabled=true;const x=it.ops[i];b.classList.add(x.ok?'ok':(i===j?'no':'dim'))});
 const ref=`<p class="refs">${esc(T.revisit)}: <a href="${it.ref.url}">${esc(T.slide)} ${T.qo}${esc(it.ref.t)}${T.qc} (${it.u})</a>${it.ref.anexo?` · <a href="${it.ref.anexo}">${esc(T.annex)}</a>`:''}</p>`;
 $('fb').innerHTML=`<div class="fb"><p class="v ${ok?'ok':'no'}">${esc(ok?T.correct:T.wrong)}</p>
 ${ok?'':`<p>${esc(o.f)}</p><div class="mc"><b>${esc(T.misconc)}</b>${esc(D.err[o.e]||'')}</div>`}
 <p>${ok?'':'<b>✓</b> '}${esc(c.f)}</p>${ref}</div>
 <div class="nx"><button type="button" class="btn y" id="nx">${esc(k+1<ronda.length?T.next:T.finish)}</button></div>`;
 $('nx').addEventListener('click',next);$('nx').focus({preventScroll:true});
}
function next(){k++;if(k<ronda.length)show();else summary()}
function summary(){
 const n=res.length,b=res.filter(r=>r.ok).length;ev('practica/fin/'+(unit||'todas'));
 const byO={};res.forEach(r=>{const x=byO[r.it.o]||(byO[r.it.o]=[0,0]);x[1]++;if(r.ok)x[0]++});
 const errs={};res.filter(r=>!r.ok).forEach(r=>{(errs[r.e]||(errs[r.e]=[])).push(r.it)});
 $('stage').innerHTML=`<section class="sum"><h2>${esc(T.summary)}</h2>
 <p class="big">${b}<small> / ${n} · ${Math.round(100*b/n)}%</small></p>
 <h3 style="margin-top:18px">${esc(T.by_obj)}</h3>
 <table><thead><tr><th>${esc(T.objective)}</th><th class="n">${esc(T.score)}</th></tr></thead><tbody>
 ${Object.entries(byO).sort().map(([o,[x,t]])=>`<tr><td><b>${o}</b> · ${esc(D.obj[o])}</td><td class="n">${x}/${t}<span class="meter"><i style="width:${100*x/t}%"></i></span></td></tr>`).join('')}</tbody></table>
 <h3>${esc(T.misconc_seen)}</h3>
 ${Object.keys(errs).length?`<table><tbody>${Object.entries(errs).map(([e,its])=>`<tr><td><b>${esc(D.err[e]||e)}</b><br><span class="note">${[...new Map(its.map(i=>[i.ref.url,i])).values()].map(i=>`<a href="${i.ref.url}">${esc(i.ref.t)}</a>`).join(' · ')}</span></td><td class="n">${its.length}</td></tr>`).join('')}</tbody></table>`:`<p>${esc(T.none_err)}</p>`}
 <div class="act"><button class="btn p" id="again" type="button">${esc(T.again)}</button>${b<n?`<button class="btn" id="rev2" type="button">${esc(T.review)}</button>`:''}</div></section>`;
 $('again').addEventListener('click',()=>start(false));if($('rev2'))$('rev2').addEventListener('click',()=>start(true));
 $('stage').scrollIntoView({block:'start'});
}
document.addEventListener('keydown',e=>{
 if(e.target.tagName==='SELECT'||e.altKey||e.ctrlKey||e.metaKey)return;
 if(/^[1-4]$/.test(e.key)&&ronda.length&&res[k]===undefined&&$('stage').querySelector('.op')){const b=$('stage').querySelectorAll('.op')[+e.key-1];if(b)b.click()}
});
}
</script>
</body>
</html>
"""


def pagina(items, obj, err, anc, L) -> str:
    t = TXT[L]
    s = PLANTILLA
    for k, v in t.items():
        s = s.replace(f"__{k}__", v)
    s = s.replace("__sitio__", SITIO)
    datos = json.dumps(datos_pagina(items, obj, err, anc, L), ensure_ascii=False, separators=(",", ":"))
    s = s.replace("__datos__", datos.replace("</", "<\\/"))
    s = s.replace("__txt__", json.dumps(t, ensure_ascii=False).replace("</", "<\\/"))
    return s


# ---------------------------------------------------------------- QTI 1.2 para Canvas
def _qti_item(it, L, puntos=1.0, con_retro=True):
    letras = "ABCD"
    iid = it["id"]
    opciones = "".join(
        f'<response_label ident="{iid}_{letras[j]}"><material><mattext texttype="text/plain">{html.escape(o[L])}</mattext></material></response_label>'
        for j, o in enumerate(it["opciones"]))
    correcta = letras[[bool(o.get("correcta")) for o in it["opciones"]].index(True)]
    retro_cond, retro_txt = "", ""
    if con_retro:
        for j, o in enumerate(it["opciones"]):
            retro_cond += (f'<respcondition continue="Yes"><conditionvar><varequal respident="response1">{iid}_{letras[j]}</varequal></conditionvar>'
                           f'<displayfeedback feedbacktype="Response" linkrefid="{iid}_{letras[j]}_fb"/></respcondition>')
            retro_txt += (f'<itemfeedback ident="{iid}_{letras[j]}_fb"><flow_mat><material><mattext texttype="text/plain">'
                          f'{html.escape(o["retro"][L])}</mattext></material></flow_mat></itemfeedback>')
    return (f'<item ident="{iid}" title="{iid} · {it["objetivo"]}"><itemmetadata><qtimetadata>'
            f'<qtimetadatafield><fieldlabel>question_type</fieldlabel><fieldentry>multiple_choice_question</fieldentry></qtimetadatafield>'
            f'<qtimetadatafield><fieldlabel>points_possible</fieldlabel><fieldentry>{puntos}</fieldentry></qtimetadatafield>'
            f'</qtimetadata></itemmetadata><presentation><material><mattext texttype="text/plain">{html.escape(it["enunciado"][L])}</mattext></material>'
            f'<response_lid ident="response1" rcardinality="Single"><render_choice shuffle="No">{opciones}</render_choice></response_lid></presentation>'
            f'<resprocessing><outcomes><decvar maxvalue="100" minvalue="0" varname="SCORE" vartype="Decimal"/></outcomes>{retro_cond}'
            f'<respcondition continue="No"><conditionvar><varequal respident="response1">{iid}_{correcta}</varequal></conditionvar>'
            f'<setvar action="Set" varname="SCORE">100</setvar></respcondition></resprocessing>{retro_txt}</item>')


def qti_zip(items, titulo, ruta: Path, L, con_retro=True):
    aid = "g" + uuid.uuid5(uuid.NAMESPACE_URL, titulo).hex
    cuerpo = "".join(_qti_item(orden_entrega(it), L, con_retro=con_retro) for it in items)
    evaluacion = ('<?xml version="1.0" encoding="UTF-8"?>\n<questestinterop xmlns="http://www.imsglobal.org/xsd/ims_qtiasiv1p2">'
                  f'<assessment ident="{aid}" title="{html.escape(titulo)}"><section ident="root_section">{cuerpo}</section></assessment></questestinterop>')
    manifiesto = ('<?xml version="1.0" encoding="UTF-8"?>\n<manifest identifier="m_' + aid + '" xmlns="http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1">'
                  '<metadata><schema>IMS Content</schema><schemaversion>1.1.3</schemaversion></metadata><organizations/>'
                  f'<resources><resource identifier="{aid}" type="imsqti_xmlv1p2"><file href="{aid}/{aid}.xml"/></resource></resources></manifest>')
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("imsmanifest.xml", manifiesto)
        z.writestr(f"{aid}/{aid}.xml", evaluacion)
    return ruta


# ---------------------------------------------------------------- principal
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--qti", type=Path, help="carpeta donde escribir los paquetes QTI para Canvas")
    ap.add_argument("--inventario", type=Path, help="ruta del inventario conceptual privado (YAML)")
    ap.add_argument("--solo-validar", action="store_true")
    a = ap.parse_args(argv)
    obj, err, anc = cargar_catalogos()
    items = cargar_banco()
    problemas = validar(items, obj, err, anc)
    inv = None
    if a.inventario:
        inv = yaml.safe_load(a.inventario.read_text(encoding="utf-8"))
        problemas += [f"[inventario] {x}" for x in validar(inv, obj, err, inventario=True)]
    if problemas:
        print("\n".join(problemas), file=sys.stderr)
        return 1
    print(f"Banco válido: {len(items)} reactivos ({', '.join(f'{u}: {sum(i['unidad'] == u for i in items)}' for u in UNIDADES)})"
          + (f"; inventario válido: {len(inv)} reactivos" if inv else ""))
    if a.solo_validar:
        return 0
    (RAIZ / "sitio/practica.html").write_text(pagina(items, obj, err, anc, "es"), encoding="utf-8")
    (RAIZ / "en/practica.html").write_text(pagina(items, obj, err, anc, "en"), encoding="utf-8")
    print("Escrito: sitio/practica.html, en/practica.html")
    import construir_nivel                                  # examen de posicionamiento: mismo flujo de construcción
    if construir_nivel.main([]):
        return 1
    if a.qti:
        for L in IDIOMAS:
            for u in UNIDADES:
                titulo = (f"Práctica {u} · Economía de la Vivienda" if L == "es" else f"Practice {u} · Housing Economics")
                qti_zip([i for i in items if i["unidad"] == u], titulo, a.qti / f"practica_{u}_{L}_qti.zip", L)
            if inv:
                titulo = "Inventario conceptual A1–A3" if L == "es" else "Concept inventory A1–A3"
                qti_zip(inv, titulo, a.qti / f"inventario_A1-A3_{L}_qti.zip", L, con_retro=False)
        print(f"Paquetes QTI en {a.qti}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
