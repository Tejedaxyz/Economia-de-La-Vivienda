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
| RUV (microdatos) | Banxico EconLab | Solicitud de acceso | Términos del laboratorio; **no redistribuir** | Unidad A4 |

## América Latina

| Fuente | Publicador | Acceso | Licencia o términos | Estado |
|---|---|---|---|---|
| IPVN | DANE (Colombia) | Anexo XLSX del boletín | Términos del DANE; citar | ⚠️ fijar URL y hoja |
| IPCA (433) | IBGE, vía SGS del Banco Central do Brasil | API pública sin token | Datos abiertos BCB; citar | ✅ |
| IVG-R (21340) | Banco Central do Brasil, SGS | API pública sin token | Datos abiertos BCB; citar | ⚠️ confirmar código |
| FipeZap venta residencial | FIPE | Descarga manual | Términos de FIPE; **confirmar si permite redistribuir** | ⚠️ |

## Internacional

| Fuente | Publicador | Acceso | Licencia o términos | Estado |
|---|---|---|---|---|
| Selected residential property prices (WS_SPP) | BIS | SDMX (CSV) | Términos del BIS; citar al BIS y al compilador nacional | ⚠️ confirmar clave |

## Cómo citar una serie

> Sociedad Hipotecaria Federal (2026). *Índice SHF de Precios de la Vivienda en México*, 3T2026. Consultado el AAAA-MM-DD en URL. Instantánea sha256: `abcd…`.

## Lo que no entra al repositorio

- Microdatos con restricciones de acceso (RUV de EconLab, datos de socios bajo convenio).
- Datos de portales inmobiliarios obtenidos sin permiso del titular o contra sus términos de servicio.
- Tokens: viven en `.env`, que está en `.gitignore`.
