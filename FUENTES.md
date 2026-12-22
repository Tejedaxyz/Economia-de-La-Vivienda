# Fuentes de datos

Regla del curso: **toda cifra cita a su publicador original**. Este archivo y `datos/fuentes.yaml` son la referencia; `datos/congelados/manifiesto.json` registra, para cada instantánea real, la URL (sin token), la fecha de descarga, el periodo cubierto y su sha256.

Estado de cada entrada: ✅ identificador confirmado · ⚠️ confirmar en el catálogo del publicador antes de congelar (`verificado: false`).

## México

| Fuente | Publicador | Acceso | Licencia o términos | Estado |
|---|---|---|---|---|
| Tasa objetivo (SF61745) | Banco de México, SIE | API REST con token (`Bmx-Token`) | Términos del SIE; citar a Banxico | ✅ |
| TIIE 28 días (SF43783) | Banco de México, SIE | API REST con token | Términos del SIE; citar a Banxico | ✅ |
| INPC general (SP1) | INEGI, vía SIE de Banxico | API REST con token | Términos de libre uso de la información del INEGI | ✅ |
| Tasa de créditos a la vivienda | Banco de México, SIE | API REST con token | Términos del SIE | ⚠️ elegir serie |
| Índice SHF de Precios de la Vivienda | Sociedad Hipotecaria Federal | CSV de datos abiertos | Libre Uso MX | ⚠️ fijar URL |
| ENIGH 2024, Censo 2020, ENOE, DENUE | INEGI | Microdatos / API con token | Términos de libre uso del INEGI | Unidades A2–A3, B4 |
| SNIIV | CONAVI | Portal y datos abiertos | Libre Uso MX | Unidad B3 |
| Tasa de informalidad laboral (TIL1) | INEGI, ENOE | API BIE con token | Términos de libre uso del INEGI | ⚠️ fijar indicador |
| Morosidad del crédito a la vivienda | Banco de México, SIE (CNBV) | API REST con token | Términos del SIE | ⚠️ elegir serie |
| Financiamientos por organismo (SNIIV) | CONAVI | CSV de datos abiertos | Libre Uso MX | ⚠️ fijar URL |
| RUV (microdatos) | Banxico EconLab | Solicitud de acceso | Términos del laboratorio; **no redistribuir** | Unidad A4 |

## América Latina

| Fuente | Publicador | Acceso | Licencia o términos | Estado |
|---|---|---|---|---|
| IPVN | DANE (Colombia) | Anexo XLSX del boletín | Términos del DANE; citar | ⚠️ fijar URL y hoja |
| IPCA (433) | IBGE, vía SGS del Banco Central do Brasil | API pública sin token | Datos abiertos BCB; citar | ✅ |
| IVG-R (21340) | Banco Central do Brasil, SGS | API pública sin token | Datos abiertos BCB; citar | ⚠️ confirmar código |
| Precio por m² en Lima, 12 distritos (PD37945PQ) | BCRP, BCRPData (con datos de Urbania) | API pública sin token | Condiciones de uso de BCRPData; citar | ✅ |
| FipeZap venta residencial | FIPE | Descarga manual | Términos de FIPE; **confirmar si permite redistribuir** | ⚠️ |

## Internacional

| Fuente | Publicador | Acceso | Licencia o términos | Estado |
|---|---|---|---|---|
| Selected residential property prices, México real (Q.MX.R.628) | BIS | SDMX (CSV) | Términos del BIS; citar al BIS y al compilador nacional | ✅ |
| Ídem Colombia, Brasil, Chile, Perú (Q.{país}.R.628) y variación anual real de México (Q.MX.R.771) | BIS | SDMX (CSV) | Términos del BIS | ⚠️ confirmar clave |

## Hechos empíricos de documento

Las cifras que no vienen de una API (ENVI 2026, Encuesta Intercensal 2025, ENIGH 2024, Conavi, BBVA Research, BID, CChC) están en `datos/hechos/`, una fila por cifra con su ficha de medición y la URL del documento. Son el respaldo del [fact sheet empírico](https://tejedaxyz.github.io/Economia-de-La-Vivienda/hechos.html). Se leen con `vivienda.datos.hechos()`.

## Cómo citar una serie

> Sociedad Hipotecaria Federal (2026). *Índice SHF de Precios de la Vivienda en México*, 3T2026. Consultado el AAAA-MM-DD en URL. Instantánea sha256: `abcd…`.

## Lo que no entra al repositorio

- Microdatos con restricciones de acceso (RUV de EconLab, datos de socios bajo convenio).
- Datos de portales inmobiliarios obtenidos sin permiso del titular o contra sus términos de servicio.
- Tokens: viven en `.env`, que está en `.gitignore`.
