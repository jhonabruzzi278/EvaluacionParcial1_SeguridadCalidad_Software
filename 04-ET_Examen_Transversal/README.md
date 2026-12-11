# ET — Evaluación Final Transversal · ISY1102-003V

Seguridad y Calidad en el Desarrollo de Software · **40 % de la nota semestral** (informe grupal 8 % + presentación individual 32 %)

| | |
|---|---|
| **Fecha / hora / sala** | Jueves 17-dic-2026 · 19:00–22:30 · LPC-1 |
| **Presentación** | **10 min por grupo + 5 min de preguntas**; participan los tres (nota individual) |
| **Entrega** | AVA, apartado «examen transversal», hasta el 17-dic a las 23:59 |
| **Nombre del informe** | `ET_SECCION_GRUPO_X.pdf` → `ET_003V_GRUPO_<n>.pdf` |
| **Formato del informe** | Títulos Arial 14, cuerpo Arial 11, interlineado 1,5, márgenes normales, portada con nombre completo, carrera, sección, docente y fecha |

Análisis completo de la pauta, indicadores y brechas: [`00_Analisis_Pauta_ET.md`](00_Analisis_Pauta_ET.md). **Auditoría indicador por indicador contra la rúbrica:** [`Auditoria_Rubrica_ET.md`](Auditoria_Rubrica_ET.md).

## Contenido de esta carpeta

| Carpeta | Qué hay | Estado |
|---|---|---|
| `Pautas/` | Pauta del encargo, pauta de la presentación y guía Docker del ET (PDF del docente) | listo |
| `Informe/` | `generar_informe.py` → `ET_003V_GRUPO_X_BORRADOR.pdf` (9 apartados, 33 págs.), diagrama de controles automatizados y capturas | **borrador completo**; faltan las partes que dependen del ERS y del código del ET |
| `Presentacion/` | `generar_presentacion.py` → `ET_Presentacion_Atlas.pptx` (13 láminas, notas del orador, 10 min) | listo para ensayar |
| `Defensa/` | `documento_defensa.md` y su PDF: guion cronometrado, trazabilidad, 27 preguntas con respuesta, datos clave | listo |
| `Evidencias/` | Un `.txt` por caso (30 del plan + 3 casos nuevos PT-NEW + 2 del ERS v2.0), `resultados_ejecucion.json`, `resumen_ejecucion.md`, `gate_resultado.txt`, ZAP, Gitleaks, Semgrep y Trivy | ejecución sobre la versión corregida de Atlas del equipo |

## Qué falta (depende de material que no está en el repo)

1. ~~ERS nuevo del ET~~ **Recibido y ya incorporado**: es el ERS v2.0 del 24-jun-2026 (`00-Comun/ERS/ERS_Atlas_v2.0_384771415.pdf`). Cambios y su efecto en las pruebas: [`ERS_v2_cambios.md`](ERS_v2_cambios.md).
2. **`CodigoFuenteETA.zip`**: el código a evaluar lo entrega el docente; es lo que hoy deja **3 recuadros PENDIENTE** en el informe (ejecución, resultados de PT-FUNC-012, 013 y PT-USAB-004, y conclusiones). Hay que descomprimirlo fuera de `CodigoFuenteA/`, levantarlo con la guía Docker (`docker-compose up -d`; puertos de ejemplo 3333 / 4444 / 15442) y volver a ejecutar. Las cifras del informe y de la presentación se leen de `Evidencias/`, así que se regeneran solas.
3. **Número de grupo** (para el nombre del PDF). Los nombres de los integrantes se dejan como están, por indicación del equipo.

## Cómo regenerar todo

```powershell
# 1) Levantar Atlas y ejecutar (ver sección 7 del informe y 00-Comun/Herramientas/)
$env:ATLAS_EV_DIR = "04-ET_Examen_Transversal/Evidencias"
python 00-Comun/Herramientas/ejecucion/ejecutar_api.py
python 00-Comun/Herramientas/ejecucion/consolidar.py

# 2) Generar los entregables
python 04-ET_Examen_Transversal/Informe/generar_informe.py            # borrador con recuadros PENDIENTE
$env:ET_FINAL = "1"; python 04-ET_Examen_Transversal/Informe/generar_informe.py   # versión final: ET_003V_GRUPO_X.pdf
python 04-ET_Examen_Transversal/Presentacion/generar_presentacion.py
python 04-ET_Examen_Transversal/Defensa/generar_pdf.py
```

Requiere Google Chrome (impresión a PDF), `python-pptx` y `matplotlib`. Los scripts de ejecución escriben en la carpeta de `ATLAS_EV_DIR`; sin esa variable escriben en la evidencia de EP3.

## Resultado actual (versión corregida de Atlas)

30 casos: **11 aprobados · 16 fallidos · 3 no ejecutados** (EP3: 7 · 20 · 3). Los 4 incidentes críticos quedaron cerrados y el gate resulta **APROBADO**. Abiertos: TLS, cifrado de datos bancarios, cabeceras de seguridad, validación de archivos, retardo artificial de 4 s, paginación, respaldo, accesibilidad y responsividad móvil; ZAP agrega una alerta alta sobre la versión de nginx.

## Calendario hasta la entrega

| Fecha | Qué |
|---|---|
| 12-dic | Incorporar ERS y código del ET; ejecutar sobre esa versión |
| 13–14-dic | Completar §1, §2, §4 y conclusiones; regenerar con `ET_FINAL=1` |
| 15-dic | Revisión cruzada del informe y de la presentación |
| 16-dic | Ensayo cronometrado (10 min + 5 min de preguntas) con los tres |
| 17-dic | Subir informe, PPT y documento de defensa antes de las 23:59; presentar a las 19:00 |
