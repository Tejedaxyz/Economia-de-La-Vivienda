# Guion de diapositivas: unidades A2–B6

> Las 12 unidades ya están desarrolladas en Quarto (`diapositivas/A2/` … `B6/`). Este guion se conserva como índice temático de cada unidad.

Plantilla: `A1/A1.qmd` (tema `_tema/vivienda.scss`, figuras generadas por `figuras_curso.py`).
Cada unidad sigue la misma estructura: **pregunta → objetivos → modelo → medición en México y la región → identificación → laboratorio → lecturas → créditos**. Entre 22 y 30 láminas por unidad; cada figura sale de código y datos congelados.

Convenciones: ★ lectura obligatoria · 🧪 laboratorio · 📐 derivación en pizarrón · ⚠ dato que debe congelarse antes de presentar.

---

## A2 · Costo de uso, tenencia y demanda (semana 3, sesiones 5–6)

**Pregunta:** ¿por qué un hogar renta o compra, y cuánto vivienda demanda?

1. Del Laboratorio 0 al modelo: arbitraje renta–compra 📐
2. Costo de uso completo: impuestos, deducción de intereses, apalancamiento, enganche
3. Restricciones de crédito: cuando el arbitraje no se cumple (hogares sin acceso)
4. INFONAVIT y FOVISSSTE: el $i$ relevante para cada tipo de trabajador
5. Tenencia en México: propia, rentada, prestada, familiar ⚠ ENIGH 2024
6. Demanda de servicios habitacionales: elasticidad ingreso y precio
7. Ingreso permanente vs. corriente; ciclo de vida
8. Estimación con ENIGH: gasto en vivienda (incluye renta imputada) sobre ingreso
9. Variables instrumentales para el ingreso permanente
10. Lo que cambia con informalidad laboral (F/I/U/N, ENOE)
11. 🧪 Extensión del Lab 0: precio fundamental por zona metropolitana
12. ★ Poterba (1984); ★ Himmelberg, Mayer y Sinai (2005)

## A3 · Equilibrio espacial y economía urbana (semanas 4–5, sesiones 7–10)

**Pregunta:** ¿por qué un m² cuesta diez veces más en una colonia que en otra de la misma ciudad?

1. Ciudad monocéntrica (Alonso-Muth-Mills): gradiente de renta y densidad 📐
2. Estática comparativa: ingreso, costo de transporte, población
3. Rosen-Roback: salarios y rentas capitalizan amenidades 📐
4. Índices de calidad de vida a partir de salarios y rentas
5. Modelos cuantitativos espaciales: Ahlfeldt et al. (2015), mercado de suelo con conmutación
6. Ciudades policéntricas mexicanas: subcentros de empleo con DENUE
7. Medición: celdas H3, distancia por red vial (OSM), tiempo de traslado
8. 🧪 Gradiente de precios y densidad en la ZMVM (Tarea 2)
9. Problema de identificación: amenidades endógenas
10. ★ Roback (1982); ★ Ahlfeldt, Redding, Sturm y Wolf (2015); Redding y Rossi-Hansberg (2017)

## A4 · Oferta, suelo y regulación (semana 7, sesiones 13–14)

**Pregunta:** ¿por qué en unas ciudades sube el precio y en otras sube el número de viviendas?

1. Elasticidad de oferta: teoría y por qué importa para precios 📐
2. Saiz (2010): geografía (pendiente, agua) y regulación
3. Precio vs. costo de construcción: la «cuña regulatoria» (Glaeser, Gyourko y Saks)
4. Microgeografía de la oferta (Baum-Snow y Han, 2024)
5. México: vivienda periférica de los 2000, abandono y perímetros de contención urbana
6. Suelo ejidal como oferta potencial (enlace con B4)
7. Medición con RUV (EconLab Banxico) y huellas de edificios ⚠ acceso EconLab
8. 🧪 Elasticidad municipal con pendiente, agua y Open Buildings
9. ★ Saiz (2010); Glaeser, Gyourko y Saks (2005); Baum-Snow y Han (2024)

## A5 · Hedónicos, valuación automática e IA (semanas 8–9, sesiones 15–18)

**Pregunta:** ¿qué tan bien puede una máquina valuar una vivienda, y qué no puede decidir por nosotros?

1. Rosen (1974): precios implícitos y la identificación de la demanda por características 📐
2. Del hedónico lineal al AVM: árboles, boosting, redes
3. Validación espacial por bloques: por qué la validación aleatoria miente
4. Métricas que importan: error porcentual mediano, sesgo por segmento, cobertura
5. Equidad: errores sistemáticos por nivel de precio y por zona
6. Doble aprendizaje automático: prima de una amenidad con controles flexibles 📐
7. Gans (2025): la IA abarata la predicción; el juicio decide la pérdida relevante
8. Sistemas: AVM masivos y sus efectos (bullwhip de valuación, retroalimentación de precios)
9. Datos de anuncios bajo convenio: términos, sesgos de precio pedido
10. 🧪 AVM con LightGBM + DoubleML (Tarea 3)
11. ★ Rosen (1974); ★ Mullainathan y Spiess (2017); Chernozhukov et al. (2018)

## A6 · Econometría espacial e identificación (semana 10, sesiones 19–20)

**Pregunta:** ¿cuánto sube el precio cuando llega una línea de transporte, y cómo sabemos que fue la línea?

1. Dependencia espacial: pesos, Moran's I, LISA
2. SAR, SEM, SDM: efectos directos, indirectos y totales (LeSage y Pace) 📐
3. Errores estándar de Conley
4. MGWR: heterogeneidad espacial de coeficientes
5. Regresión discontinua espacial: fronteras administrativas
6. Diferencias en diferencias escalonadas: estimadores robustos a efectos heterogéneos
7. Caso: Cablebús / Trolebús / Tren Maya ⚠ fechas de apertura por estación
8. 🧪 DiD escalonado + SDM con Censo 2020 por AGEB
9. ★ LeSage y Pace (2009); Fotheringham, Yang y Kang (2017); Conley (1999)

## B1 · Hipotecas, ONAVIS e impago (semana 11, sesiones 21–22)

**Pregunta:** ¿por qué los hogares dejan de pagar, y qué cambia cuando el acreedor es un fondo de los trabajadores?

1. Contratos: tasa fija, variable, en UDIS / veces salario mínimo (historia mexicana)
2. Prepago y opción de impago 📐
3. Doble disparador: capital negativo + choque de liquidez (Campbell y Cocco)
4. INFONAVIT: subcuenta de vivienda, descuento por nómina, reestructuras
5. Reforma de 2025: INFONAVIT construye y arrienda
6. Crédito bancario vs. ONAVIS: tasas, plazos, LTV ⚠ CNBV
7. Expansión del crédito y precios (Mian y Sufi)
8. 🧪 Riesgo de impago por cohorte y LTV
9. ★ Campbell y Cocco (2015); Mian y Sufi (2009)

## B2 · Vivienda y ciclo macroeconómico (semana 13, sesiones 25–26)

**Pregunta:** ¿cómo llega un aumento de tasa de Banxico al precio y al crédito de vivienda?

1. Hechos: vivienda en el ciclo (Leamer) y en el crédito (Jordà, Schularick y Taylor)
2. Colateral y restricciones: Iacoviello (2005) 📐
3. Auge y caída con expectativas: Kaplan, Mitman y Violante (2020)
4. HANK con vivienda: heterogeneidad y transmisión
5. Ficha de medición del ciclo (Hamilton) y del choque monetario
6. Identificación: proyecciones locales, choques de alta frecuencia, narrativa, proxy-IV
7. Multiplicadores por régimen: tasa alta vs. baja
8. Panel latinoamericano con BIS, BCRP, BCB
9. 🧪 Proyecciones locales con `puremacro` (Tarea 4)
10. ★ Iacoviello (2005); ★ Kaplan, Mitman y Violante (2020); Jordà (2005)

## B6 · Búsqueda, movilidad y desempleo (semana 14, sesiones 27–28)

**Pregunta:** ¿tener casa propia dificulta encontrar trabajo?

1. Precio de reserva de la vendedora y salario de reserva: el mismo problema
2. Aceptar un empleo con costo de mudarse K 📐
3. Componentes de K: transacción, tiempo de venta, capital neto, anclaje por la tasa
4. Precio = costo de reposición + costo esperado de vender 📐
5. Evidencia sobre personas: Munch et al. (2006); Fonseca y Liu (2024)
6. Conjetura de Oswald: efecto micro contra efecto macro
7. Composición y externalidad de vacantes 📐
8. México: informalidad, vivienda sin escritura y alquiler ⚠ ENVI 2026
9. 🧪 Duraciones censuradas y efecto regional con instrumento
10. ★ *Lecciones*, caps. 7–9; ★ Munch et al. (2006); ★ Head y Lloyd-Ellis (2012)

## B3 · Política de vivienda y subsidios (semana 15, sesión 29)

**Pregunta:** ¿qué funciona mejor: subsidiar al hogar, al constructor o construir directamente?

1. Incidencia de un subsidio a la demanda con oferta inelástica 📐
2. Oferta directa: Vivienda para el Bienestar, metas y localización ⚠ cifras oficiales más recientes
3. Comparativo regional: Minha Casa Minha Vida, Mi Casa Ya, Techo Propio, subsidios chilenos
4. Mejoramiento vs. vivienda nueva: Piso Firme (Cattaneo et al.)
5. Control de rentas: Diamond, McQuade y Qian (2019)
6. Mejoramiento en asentamientos: Galiani et al. (2017)
7. Diseño de evaluación ex ante: focalización, acceso a empleo, costo fiscal
8. 🧪 Evaluación ex ante de localización (Tarea 5)
9. ★ Cattaneo et al. (2009); ★ Diamond, McQuade y Qian (2019)

## B4 · Informalidad, suelo ejidal y titulación (semana 15, sesión 30)

**Pregunta:** ¿dar títulos de propiedad cambia la inversión, el trabajo y la migración?

1. Asentamientos informales y autoproducción: magnitud y medición
2. Derechos de propiedad: teoría (inversión, colateral, seguridad)
3. Perú, COFOPRI: titulación y oferta laboral (Field, 2007)
4. Argentina: experimento natural de títulos (Galiani y Schargrodsky, 2010)
5. México: ejido, PROCEDE y migración (de Janvry et al., 2015)
6. Detección de expansión informal con huellas de edificios y luces nocturnas
7. Vínculo con el mercado laboral dual F/I/U/N (ENOE)
8. 🧪 Expansión informal con Open Buildings + VIIRS
9. ★ Field (2007); Galiani y Schargrodsky (2010); de Janvry et al. (2015)

## B5 · Frontera: plataformas, clima y trabajo remoto (semana 16, sesiones 31–32)

**Pregunta:** ¿qué está cambiando el mercado de vivienda en esta década?

1. Renta de corto plazo y rentas de largo plazo (Barron, Kung y Proserpio, 2021)
2. CDMX, Cancún, Medellín con Inside Airbnb ⚠ fecha de la instantánea
3. PropTech, iBuyers y liquidez
4. Riesgo climático capitalizado: inundación, calor, agua
5. Trabajo remoto y demanda por espacio y ubicación
6. IA en el mercado: valuación, búsqueda, crédito; efectos de sistema
7. Presentaciones del proyecto final
8. ★ Barron, Kung y Proserpio (2021); Bernstein, Gustafson y Lewis (2019); Mondragon y Wieland (2022)

---

### Antes de convertir cada guion en `.qmd`

- Confirmar año, revista y volumen de cada lectura con la biblioteca institucional.
- Marcar con ⚠ cada cifra que dependa de una publicación oficial y congelar su fuente.
- Ninguna imagen de terceros: toda figura se genera con código del curso.
