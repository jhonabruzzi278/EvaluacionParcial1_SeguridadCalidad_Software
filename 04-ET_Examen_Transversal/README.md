# ET — Evaluación Final Transversal · ISY1102-003V

Seguridad y Calidad en el Desarrollo de Software · **40 % de la nota semestral** (informe grupal 8 % + presentación individual 32 %)

| | |
|---|---|
| **Fecha / hora / sala** | Jueves 17-dic-2026 · 19:00–22:30 · LPC-1 |
| **Presentación** | **10 min por grupo + 5 min de preguntas**; participan los tres (nota individual) |
| **Entrega** | AVA, apartado «examen transversal», hasta el 17-dic a las 23:59 |
| **Nombre del informe** | `ET_SECCION_GRUPO_X.pdf` → se entrega como `ET_003V_GRUPO_X.pdf`, sin número de grupo, por decisión del equipo |
| **Formato del informe** | Títulos Arial 14, cuerpo Arial 11, interlineado 1,5, márgenes normales, portada con nombre completo, carrera, sección, docente y fecha |

Análisis completo de la pauta, indicadores y brechas: [`00_Analisis_Pauta_ET.md`](00_Analisis_Pauta_ET.md). **Auditoría indicador por indicador contra la rúbrica:** [`Auditoria_Rubrica_ET.md`](Auditoria_Rubrica_ET.md).

## Contenido de esta carpeta

| Carpeta | Qué hay | Estado |
|---|---|---|
| `Pautas/` | Pauta del encargo, pauta de la presentación y guía Docker del ET (PDF del docente) | listo |
| `Informe/` | `generar_informe.py` → **`ET_003V_GRUPO_X.pdf`** (9 apartados, 36 págs.), diagrama de controles automatizados y capturas | **final**; listo para subir |
| `Presentacion/` | `generar_presentacion.py` → `ET_Presentacion_Atlas.pptx` (13 láminas, notas del orador, 10 min) | listo para ensayar |
| `Defensa/` | `documento_presentacion.md` → PDF que se sube a AVA; `documento_defensa.md`: preguntas y respuestas para estudiar (solo equipo); `guia_de_estudio.md` | listo |
| `Evidencias/` | Un `.txt` por caso (30 del plan + 3 casos nuevos PT-NEW + 2 del ERS v2.0), `resultados_ejecucion.json`, `resumen_ejecucion.md`, `gate_resultado.txt`, ZAP, Gitleaks, Semgrep y Trivy | ejecución sobre la versión corregida de Atlas del equipo |

## Qué falta

1. **Nombre del PDF**: se entrega como `ET_003V_GRUPO_X.pdf`, sin número de grupo, por decisión del equipo. Los nombres de los integrantes se dejan como están.
2. **Ensayo cronometrado** de la presentación (10 min + 5 min de preguntas) con los tres.
3. **Subir a AVA** (apartado «examen transversal», hasta el 17-dic 23:59): el informe PDF, el PPT y el documento de defensa.

**Sobre el código evaluado.** En AVA no se publicó un archivo de código distinto (solo pautas, ERS del Caso A y guía Docker), por lo que se evaluó `CodigoFuenteA` en su versión corregida. El informe lo declara en la sección 5.3 y en las limitaciones. Si el docente publica `CodigoFuenteETA.zip`, se vuelve a ejecutar con `ATLAS_EV_DIR`, `ejecutar_ers2.py` (variables `RUTA_*` para otros endpoints) y se regenera todo.

## Cómo regenerar todo

```powershell
# 1) Levantar Atlas y ejecutar (ver sección 7 del informe y 00-Comun/Herramientas/)
$env:ATLAS_EV_DIR = "04-ET_Examen_Transversal/Evidencias"
python 00-Comun/Herramientas/ejecucion/ejecutar_api.py
python 00-Comun/Herramientas/ejecucion/consolidar.py
python 00-Comun/Herramientas/ejecucion/ejecutar_nuevos.py   # PT-NEW-001 a 003
python 00-Comun/Herramientas/ejecucion/ejecutar_ers2.py     # PT-FUNC-012, 013 y PT-USAB-004

# 2) Generar los entregables
$env:ET_FINAL = "1"; python 04-ET_Examen_Transversal/Informe/generar_informe.py   # genera ET_003V_GRUPO_X.pdf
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
