/* Métricas anónimas del curso Economía de la Vivienda · MX-LatAm (GoatCounter).
 *
 * Qué cuenta: visitas por página, país, dispositivo y sitio de origen, más eventos agregados del
 * examen de posicionamiento y de la práctica (nivel de entrada, avance, preguntas falladas) y las
 * descargas del libro y clics en enlaces marcados con data-evento (p. ej. el resumen en audio). Qué NO cuenta: nombres, correos, respuestas individuales ni identificadores.
 * Sin cookies. Respeta «Do Not Track» y Global Privacy Control. Ver README, «Métricas y privacidad».
 *
 * Para activarlo basta con poner el código de la cuenta de GoatCounter en CODIGO
 * (p. ej. 'vivienda-mx' para https://vivienda-mx.goatcounter.com). Vacío = no se envía nada.
 */
(function () {
  'use strict';
  var CODIGO = 'vivienda';

  var cola = [];
  var lang = (document.documentElement.lang || 'es').slice(0, 2);
  var listo = function () { return window.goatcounter && typeof window.goatcounter.count === 'function'; };

  // Eventos con nombre «idioma/sección/detalle», p. ej. «es/nivel/fin/intermedio».
  window.vivEvento = function (nombre, titulo) {
    var e = { path: lang + '/' + nombre, title: titulo || nombre, event: true };
    if (listo()) { try { window.goatcounter.count(e); } catch (err) { /* sin red: se ignora */ } }
    else cola.push(e);
  };

  var dnt = navigator.doNotTrack === '1' || window.doNotTrack === '1' || navigator.globalPrivacyControl === true;
  if (!CODIGO || dnt || location.protocol === 'file:') { window.vivEvento = function () {}; return; }

  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://gc.zgo.at/count.js';
  s.setAttribute('data-goatcounter', 'https://' + CODIGO + '.goatcounter.com/count');
  s.onload = function () {
    if (!listo()) return;
    while (cola.length) { try { window.goatcounter.count(cola.shift()); } catch (err) { break; } }
  };
  document.head.appendChild(s);

  // Descargas (PDF del libro) y salidas al repositorio o a Codespaces: un evento por clic.
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
    if (!a) return;
    if (a.dataset && a.dataset.evento) { window.vivEvento(a.dataset.evento); return; }
    var h = a.getAttribute('href') || '';
    var archivo = h.split('#')[0].split('?')[0].split('/').pop();
    if (/\.pdf$/i.test(archivo)) window.vivEvento('descarga/' + archivo, a.textContent.trim().slice(0, 80));
    else if (/codespaces|\/codespaces\/new/i.test(h)) window.vivEvento('salida/codespaces');
    else if (/github\.com\/Tejedaxyz\/Economia-de-La-Vivienda/i.test(h)) {
      var m = h.match(/\/(labs|en\/labs)\/([^/#?]+)/);
      window.vivEvento(m ? 'salida/laboratorio/' + m[2].replace(/\.ipynb$/, '') : 'salida/repositorio');
    }
  }, true);
})();
