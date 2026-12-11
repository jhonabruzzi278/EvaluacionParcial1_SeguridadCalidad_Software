# ISY1102 Seguridad y Calidad en el Desarrollo de Software — EP1 · EP3 · EP4 · ET

## Verificando la calidad, seguridad y cumplimiento normativo — Sistema Atlas

| | |
|---|---|
| **Asignatura** | ISY1102 — Seguridad y Calidad en el Desarrollo de Software (Duoc UC) |
| **Caso semestral** | Atlas — plataforma web de gestión de clientes y contratos para pymes |
| **EP3** | Encargo grupal — informe (12 %) |
| **EP4** | Presentación **individual** — defensa de 10 min + 5 min de preguntas (28 %) |
| **ET** | Examen Transversal — encargo y presentación **grupal** de 15 min (40 %). **Jueves 17-dic-2026, 19:00–22:30, sala LPC-1; insumos hasta las 23:59 de ese día** |
| **Integrantes** | Victor Silva · Jonathan Guerra · Darlette Morales |
| **Carrera / Sección** | Ingeniería en Informática · 003V |
| **Docente** | Cristian Eduardo Medina Cespedes |

> Este repositorio continúa el trabajo de EP1 (plan de pruebas). Los archivos de EP1 y del cuestionario EVA2 están en `01-EP1_Plan_de_Pruebas/`.

## Estado actual

| Frente | Estado |
|---|---|
| Análisis de rúbricas EP3/EP4 | ✅ `00-Comun/Analisis_Rubricas/analisis_rubricas_EP3_EP4.md` |
| Trazabilidad contra el ERS real (42 req. → plan completo de 30 casos) | ✅ `00-Comun/Matrices/matriz_trazabilidad.md` (validada: 42/42). El informe presenta un **subconjunto priorizado de 10 casos** (alcance: 16 de los 42 requerimientos; ver `02-EP3_Informe/Entrega/`) |
| Revisión estática manual del código | ✅ 19 hallazgos con archivo:línea, todos contrastados con la ejecución — `02-EP3_Informe/Secciones/09-Analisis_Estatico/` e informe §5.4 |
| SonarQube ejecutado en Docker | ✅ Resultado real (29-oct-2026, imagen `sonarqube:community` 26.10.0, copia con dependencias): 4 vulnerabilidades (1 Blocker), 25 bugs, 9 code smells — `02-EP3_Informe/Evidencias/estatico/`, `08-Ejecucion_Pruebas` §2c y Anexo B del informe. Confirma H-08, H-10, H-11 |
| Semgrep, Gitleaks, Trivy, OWASP ZAP, k6, Lighthouse/axe | ✅ Ejecutadas en Docker (29-oct-2026); resultados en `02-EP3_Informe/Evidencias/estatico/herramientas/` y `02-EP3_Informe/Evidencias/ejecucion/` |
| Ejecución de casos de prueba | ✅ **27 de los 30 casos del plan completo ejecutados** en el Docker local de Atlas (7 aprobados, 20 fallidos; 3 no ejecutados: USAB-002, USAB-003, COMP-002). **El informe presenta 10 casos priorizados** (FUNC-001, 002, 008, 010; SEG-001, 002, 008, 009; PERF-001; USAB-001): 1 aprobado y 9 fallidos, 12 incidentes (4 críticos). Evidencia por caso en `02-EP3_Informe/Evidencias/ejecucion/`, resumen en `resumen_ejecucion.md`; scripts en `00-Comun/Herramientas/ejecucion/` |
| Feedback del docente a EP1 (86/100) | ✅ recibido: `01-EP1_Plan_de_Pruebas/Feedback_EP1_docente.md`. Debilidad: IE5 cobertura 6/20; índice no definido |
| Índice definido del informe | ✅ `02-EP3_Informe/Secciones/00-Indice/indice_informe_EP3.md` |
| Sección 7 Cobertura, pertinencia y coherencia reescrita | ✅ `02-EP3_Informe/Secciones/07-Analisis_Cobertura/` (plan completo de 30 casos; el informe final usa el análisis del alcance de 10 casos, §4.2) |
| Casos detallados del plan completo (8 completos + 22 fichas) con rutas reales | ✅ `02-EP3_Informe/Secciones/06-Casos_Prueba/` (el informe detalla 10 casos priorizados) |
| Proyecto Atlas levantado con Docker Compose | ✅ atlas-frontend :3350, atlas-backend :4450, atlas-postgres y SonarQube :9000 en el equipo local (se construye desde una copia con `package-lock.json`; ver `00-Comun/Herramientas/ejecucion/README.md`) |
| Guía de herramientas (todas ejecutadas) | ✅ `00-Comun/Herramientas/` |
| Análisis ético-normativo | ✅ sección 6 del informe (resultados frente a normativa, ética, recomendaciones y conclusión) |
| Informe final Word sobre la **plantilla del docente** | ✅ Generado con resultados reales: `02-EP3_Informe/Entrega/EP3_ISY1102_Informe_Atlas.docx` (28 págs.; auditado contra la pauta en `02-EP3_Informe/Analisis/cumplimiento_informe_EP3.md`: alcance, objetivos, cronograma, 11 tipos de prueba clasificados, 10 casos detallados, análisis de cobertura/pertinencia/coherencia, ejecución con resultados reales, ético-normativo, matriz y capturas de SonarQube). Regenerable con `02-EP3_Informe/Generador_Informe/make.sh`. Falta: confirmar la fecha de portada (29-oct-2026) y los apellidos completos |
| Diapositivas EP4 | 🟡 guion y **pautas para armar el Prezi** listos en `03-EP4_Presentacion/` (`guion_defensa.md`, `pautas_prezi.md`); presentación sin crear |

## Estructura (una carpeta por evaluación)

```
.
├── 00-Comun/                      Lo que usan varias evaluaciones
│   ├── ERS/                       SRS de Atlas (requerimientos)
│   ├── Analisis_Rubricas/         Análisis de las pautas EP3 y EP4
│   ├── Herramientas/              Guía, scripts de ejecución, k6 y SonarQube
│   └── Matrices/                  Matriz de trazabilidad (plan de 30 casos)
├── 01-EP1_Plan_de_Pruebas/        EP1 + cuestionario EVA2 (ciclo anterior, cerrado)
│   ├── Entregado/                 Informe EP1 entregado
│   └── pauta, formato, feedback del docente, README_EP1, GUIA_EVA2
├── 02-EP3_Informe/                EP3: informe de ejecución de pruebas (12 %)
│   ├── Pauta_EP3_*.pdf
│   ├── Analisis/                  Cumplimiento del informe contra la pauta
│   ├── Secciones/                 Secciones fuente del informe (00-Indice … 10-Analisis_Etico_Normativo)
│   ├── Entrega/                   Plantilla del docente + informe final .docx y vista previa .pdf
│   ├── Generador_Informe/         Regenera el .docx (make.sh)
│   └── Evidencias/                ejecucion/ (logs, capturas, k6, ZAP) · estatico/ (SonarQube, Semgrep, Gitleaks, Trivy)
├── 03-EP4_Presentacion/           EP4: pauta, guion de defensa y pautas del Prezi (28 %)
├── 04-ET_Examen_Transversal/      ET: PPT, informe de ejecución actualizada y defensa (40 %)
└── CodigoFuenteA/                 Código del sistema Atlas (en la raíz: Docker Compose y CI/CD dependen de esta ruta)
```

## Reglas de trabajo

1. **No modificar** los documentos base (pautas, ERS, plantillas) ni `CodigoFuenteA/` sin que el cambio quede registrado (p. ej. correcciones de incidentes).
2. **Solo se registra lo ejecutado.** Un caso sin evidencia está "No ejecutado".
3. Pruebas intrusivas **solo** contra el entorno Docker local de la asignatura, con datos ficticios.
4. Cada incidente: `INC → caso → requerimiento → evidencia → norma`.
5. La defensa es individual: los tres deben dominar todo el flujo.

## Levantar el sistema

```bash
cd CodigoFuenteA
docker compose up --build
# Front: http://localhost:3350   API: http://localhost:4450   Swagger: http://localhost:4450/docs
```

## Formato obligatorio del informe

Word o PDF · títulos Arial 12 · cuerpo Arial 11 · interlineado 1,5 · justificado · portada (integrantes, carrera, sección, docente, fecha) · lenguaje formal técnico · capturas legibles · subir a AVA el día de la evaluación.

El informe usa la **plantilla oficial del docente** (`02-EP3_Informe/Entrega/EP3_ISY1102_Estudiante_Formato_Informe.docx`: portada, índice, secciones 1–5, tabla de caso y escala de criticidad). Se agregaron lo que la pauta exige y la plantilla no trae: alcance, objetivos y cronograma (IE7), análisis de cobertura, pertinencia y coherencia (IE9), la sección 6 (análisis ético-normativo) y los anexos A (matriz) y B (SonarQube); si el docente no los quiere, se pueden eliminar. La escala de criticidad del informe usa los nombres de la plantilla (CRÍTICO/GRAVE/MODERADO/LEVE) y equivale a Crítica/Alta/Media/Baja del registro interno.

## Siguientes pasos

1. Completar en la portada del informe la **fecha de entrega** y los **apellidos completos** de los integrantes; abrir el .docx en Word y actualizar los índices (clic derecho → Actualizar campo).
2. Revisar el informe contra la evidencia (`02-EP3_Informe/Evidencias/ejecucion/`) y confirmar quién figura como ejecutor de las pruebas.
3. Armar el Prezi siguiendo `03-EP4_Presentacion/pautas_prezi.md` y ensayar la defensa individual (10 min + 5 min de preguntas).
4. Fuera del alcance del informe, para ampliarlo: pruebas con adultos mayores (PT-USAB-002/003) y compatibilidad en Firefox/Edge/Safari (PT-COMP-002), y los demás casos del plan completo.
5. Reproducir la ejecución: `docker compose up --build` en una copia de `CodigoFuenteA` con `package-lock.json` generado (ver `00-Comun/Herramientas/ejecucion/README.md`) y regenerar el informe con `bash 02-EP3_Informe/Generador_Informe/make.sh`.
