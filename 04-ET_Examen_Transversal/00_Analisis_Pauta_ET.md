# Análisis de la pauta del ET (Evaluación Final Transversal) — ISY1102

Fuentes: `Pautas/ET_Pauta_Encargo_384771413.pdf` · `Pautas/ET_Pauta_Presentacion_384771418.pdf` · `Pautas/ET_Guia_Docker_384771417.pdf` · aviso del docente (fecha, hora, sala e insumos).

## 1. Qué se evalúa

| | Encargo (informe) | Presentación |
|---|---|---|
| Peso en el ET | **8 %** | **32 %** |
| Modalidad | **Grupal** | **Individual** (la nota de cada integrante depende de su exposición y sus respuestas) |
| Entrega | PDF `ET_SECCION_GRUPO_X.pdf` en AVA, apartado «examen transversal» | Presentación en vivo: **10 min por grupo + 5 min de preguntas**; deben participar todos |
| Indicadores | IE1, IE3, IE5, IE7, IE9, IE11 | IE2, IE4, IE6, IE8, IE10, IE12 |

**El 80 % del ET sale de lo que cada uno diga y responda.** El informe pesa poco, pero es la base de lo que se expone.

Aviso del docente: jueves **17-dic-2026**, 19:00–22:30, sala **LPC-1**; insumos (PPT, informe de ejecución actualizada y documento de defensa) hasta las **23:59** de ese día. «15 minutos» del aviso = 10 de exposición + 5 de preguntas.

## 2. Qué cambió respecto de EP3/EP4

1. **El sistema cambió.** La pauta dice que Atlas tiene *funcionalidades nuevas* y *vulnerabilidades corregidas*, y que el **ERS nuevo** detalla modificaciones, alcances, casos de uso y arquitectura. Es una **nueva iteración** de control de calidad, no una repetición.
2. **El código a probar lo entrega el docente** (`CodigoFuenteETA.zip`, caso A). Se levanta con `docker-compose up -d`, trae `.env` con variables y expone frontend, API (`/docs`) y base de datos en puertos que pueden variar (ejemplo de la guía: 3333 / 4444 / 15442).
3. **Hay un tema nuevo: plan de mantenimiento** (IE11 en el informe, IE12 en la presentación, 12 % cada uno). No existía en EP3/EP4.
4. **IL 3.2 y 3.3:** diagramas de integración de controles de seguridad automatizados y uso de automatización de pruebas. Ya hay material (CI/CD, `devsecops.yml`, scripts), falta el diagrama.
5. **Formato distinto al de EP3:** títulos **Arial 14** (EP3 usó 12), cuerpo Arial 11, interlineado 1,5, márgenes normales, portada con nombre completo de cada integrante, carrera, sección, docente y fecha, lenguaje formal técnico.

## 3. Estructura obligatoria del informe (9 apartados)

1. Introducción y contexto del sistema (empresa, objetivos, arquitectura)
2. Clasificación de requerimientos (funcionales, no funcionales, seguridad, normativos)
3. Ajustes del plan de pruebas (estrategia, tipos de prueba, criterios de aceptación, herramientas)
4. Diseño de casos de prueba (entradas, salidas esperadas, resultados) — **casos nuevos**
5. Ejecución de pruebas (pruebas diseñadas y automatizadas, registro en esta iteración)
6. Resultados, evidencias y capturas (resultados, capturas, análisis de hallazgos)
7. Propuesta de mejora
8. Conclusiones sobre calidad, seguridad y cumplimiento normativo
9. Anexos

## 4. Estructura obligatoria de la presentación (10 min)

1. Introducción · 2. Reajustes en la estrategia y enfoque del plan · 3. Reajustes de las pruebas efectuadas · 4. Incidentes funcionales, no funcionales, normativos y legales · 5. Resumen de propuestas de mejora · 6. Conclusión de calidad, seguridad y cumplimiento normativo.

## 5. Indicadores y dónde se cubren

### Informe (grupal, 8 %)

| IE | Peso | Qué exige para el 100 % | Dónde se cubre |
|---|---|---|---|
| IE1 | 12 % | Cumplimiento legal y normativo como parte del proceso de desarrollo, con ejemplos | §1, §2 (requerimientos normativos), §8 |
| IE3 | 14 % | Importancia de calidad, seguridad y cumplimiento legal, con ejemplos pertinentes | §1, §8 |
| IE5 | 19 % | Clasificar **todos** los tipos de prueba (funcionales, no funcionales, seguridad, rendimiento…) justificando propósito | §3 (tabla de tipos) |
| IE7 | **24 %** | Plan con **introducción, alcance, objetivos, estrategia, recursos y cronograma**, vinculado a requerimientos y normas | §3 y §4 |
| IE9 | 19 % | Enfoques y herramientas de seguridad y su función en detectar vulnerabilidades | §3, §5, §6 (SAST, DAST, SCA, secretos) |
| IE11 | 12 % | Analizar planes de mantenimiento vinculados a calidad, seguridad y cumplimiento durante el ciclo de vida | §7 (subsección «Plan de mantenimiento») |

### Presentación (individual, 32 %)

| IE | Peso | Qué exige | Bloque de la exposición |
|---|---|---|---|
| IE2 | 12 % | Rol de la calidad en el desarrollo, con ejemplos | 1. Introducción |
| IE4 | 14 % | Estrategia de pruebas, justificando seguridad y normativa | 2. Reajustes de la estrategia |
| IE6 | 19 % | Tipos de prueba aplicados, su **origen** e **impacto** | 3. Reajustes de las pruebas |
| IE8 | **24 %** | Proceso de ejecución con lógica, secuencia y **trazabilidad con los requerimientos** | 3 y 4 (requerimiento → caso → ejecución → evidencia → incidente) |
| IE10 | 19 % | Enfoques y herramientas de seguridad: finalidad y relevancia | 2 y 4 |
| IE12 | 12 % | Elementos del plan de mantenimiento vinculados a estándares y buenas prácticas | 5. Propuestas de mejora |

## 6. Estado de lo que ya existe y brechas

| Requisito | Estado | Acción |
|---|---|---|
| Plan de pruebas, 30 casos y trazabilidad a 42 requerimientos | Hecho (`00-Comun/Matrices/`) | Reutilizar y ajustar |
| Herramientas de seguridad (SonarQube, Semgrep, ZAP, Trivy, Gitleaks, k6) | Hecho y re-ejecutado con el código corregido | Repetir sobre el código ET |
| Análisis ético-normativo (Leyes 19.628, 21.719, 21.459, 20.422) | Hecho en EP3 | Resumir en §1/§2/§8 |
| Informe en formato ET (9 apartados, Arial 14/11) | **Borrador generado** (`Informe/`) | Completar con el ERS nuevo y el código ET |
| Diagrama de controles automatizados (IL 3.2) | **Generado** | Revisar |
| Plan de mantenimiento (IE11/IE12) | **Redactado** | Revisar con el equipo |
| Presentación PPT | **Generada** (10 min, 6 bloques) | Ensayar y repartir bloques |
| Documento de defensa y preguntas | **Redactado** | Estudiar |
| **ERS nuevo del ET** | **Recibido: ERS v2.0 del 24-jun-2026** (`00-Comun/ERS/`); cambios en `ERS_v2_cambios.md` | Incorporado al informe, la presentación y la defensa |
| **`CodigoFuenteETA.zip`** | **No publicado en AVA**; el equipo decidió usar `CodigoFuenteA` | Declarado en el informe (§5.3); re-ejecutar si el docente lo publica |
| Casos de los cambios del ERS v2.0 | PT-FUNC-012, 013 y PT-USAB-004 ejecutados: los 3 fallan (hallazgos) | Mejoras M13 a M15 |
| Casos de interfaz (USAB-001, PERF-002, COMP-001) | Ejecutados con `ejecutar_ui.py` (adaptado a Windows): los 3 fallan | Repetir sobre el código ET |

## 7. Riesgos

- **Lo ejecutado hasta ahora fue sobre nuestro `CodigoFuenteA` corregido, no sobre el código del docente.** Sirve como ensayo y como base de arneses, pero el informe final debe reportar la ejecución sobre `CodigoFuenteETA`.
- El ERS v2.0 está incorporado y sus casos, ejecutados. El código del docente (`CodigoFuenteETA`) no se publicó en AVA: se evaluó `CodigoFuenteA`, y el informe lo declara. Riesgo: que el docente esperara ver la versión con los cambios; mitigación: los casos del ERS v2.0 miden justamente esos cambios y salen como hallazgos.
- Los nombres de los integrantes quedan como figuran en el repo (Victor Silva, Jonathan Guerra, Darlette Morales), por indicación del equipo. El PDF se entrega como `ET_003V_GRUPO_X.pdf`, sin número de grupo, por decisión del equipo.
- Citar la Ley 21.719 solo con su fecha de entrada en vigor verificada.

## 8. Checklist de entrega (17-dic-2026, 23:59)

- [x] ERS v2.0 incorporado al repo
- [x] Código a evaluar definido (`CodigoFuenteA`, versión corregida) y declarado
- [ ] Re-ejecución sobre el código ET con evidencia en `Evidencias/`
- [ ] Informe actualizado, exportado como **`ET_003V_GRUPO_X.pdf`** y subido a AVA (apartado examen transversal)
- [ ] Presentación PPT subida junto con los insumos
- [ ] Documento de defensa subido
- [ ] Ensayo cronometrado: 10 min + 5 min de preguntas, con los tres integrantes hablando
