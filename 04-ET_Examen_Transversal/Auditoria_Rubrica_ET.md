# Auditoría de cumplimiento de la rúbrica del ET

Se contrastó cada indicador de las pautas (`Pautas/ET_Pauta_Encargo_384771413.pdf` y `Pautas/ET_Pauta_Presentacion_384771418.pdf`) con el borrador del informe (`Informe/ET_003V_GRUPO_X.pdf`, 36 páginas), la presentación (`Presentacion/ET_Presentacion_Atlas.pptx`, 13 láminas) y el documento de defensa.

**Escala usada:** *Cumple* = el contenido cubre todos los aspectos del nivel «Muy buen desempeño». *Cumple con reserva* = cubierto, pero con un punto que depende de material que aún no está en el repo. *Pendiente* = no se puede cubrir todavía.
Esta auditoría mide cobertura de la rúbrica, no predice la nota: la evaluación de la presentación es individual y depende de la exposición y las respuestas.

## 1. Aspectos formales del informe

| Requisito de la pauta | Estado | Verificación |
|---|---|---|
| Títulos en Arial 14 | Cumple | Medido en el PDF: todos los títulos y subtítulos a 14 pt, fuente Arial |
| Cuerpo en Arial 11, interlineado 1,5 | Cumple | Texto corrido a 11 pt con interlineado 1,5. Las tablas están a 10 pt con interlineado 1,25 para mantenerlas legibles; es la única excepción |
| Márgenes normales | Cumple | 2,54 cm en A4 |
| Portada: nombre completo de cada integrante, carrera, sección, docente, fecha | Cumple | Están los cinco datos; los nombres figuran como los definió el equipo (Victor Silva, Jonathan Guerra, Darlette Morales) |
| Lenguaje formal técnico | Cumple | Redacción en tercera persona, términos normativos y de ingeniería de software |
| Formato PDF `ET_SECCION_GRUPO_X.pdf` | Cumple con reserva | El PDF se llama `ET_003V_GRUPO_X.pdf`: sección 003V y sin número de grupo, por decisión del equipo |
| Entrega en AVA, apartado «examen transversal» | Pendiente | Acción del equipo, hasta el 17-dic 23:59 |

## 2. Los 9 apartados obligatorios del informe

| # | Apartado exigido | Dónde | Estado |
|---|---|---|---|
| 1 | Introducción y contexto (empresa, objetivos, arquitectura) | §1, p. 3–6; §1.5 cambios del ERS v2.0 y arquitectura actualizada (p. 6) | Cumple |
| 2 | Clasificación de requerimientos (funcionales, no funcionales, seguridad, normativos) | §2, p. 6–8: 42 requerimientos del ERS v2.0 | Cumple |
| 3 | Ajustes del plan (estrategia, tipos de prueba, criterios de aceptación, herramientas) | §3, p. 8–12, con los reajustes del ERS v2.0 | Cumple |
| 4 | Diseño de casos (entradas, salidas esperadas, resultados), casos **nuevos** | §4, p. 12–19: 3 casos nuevos de las correcciones, 3 casos del ERS v2.0 y 9 del plan actualizados, todos con entradas, esperado y obtenido | Cumple |
| 5 | Ejecución (pruebas diseñadas y automatizadas, registro de resultados) | §5, p. 19–20; pipeline y scripts | Cumple con reserva: sobre `CodigoFuenteA`, declarado en §5.3 |
| 6 | Resultados, evidencias y capturas (análisis de hallazgos) | §6, p. 21–29: resultados por caso, 7 figuras, herramientas, rendimiento, interfaz e incidentes | Cumple |
| 7 | Propuesta de mejora | §7, p. 29–32: 15 mejoras priorizadas y plan de mantenimiento | Cumple |
| 8 | Conclusiones sobre calidad, seguridad y cumplimiento normativo | §8, p. 32–33, incluye conformidad frente al ERS v2.0 | Cumple |
| 9 | Anexos (referencias, fragmentos de código, evidencias) | §9, p. 33–36: matriz de 36 casos, reproducción, fragmentos de código, referencias y evidencias | Cumple |

## 3. Indicadores del informe (grupal, 8 %)

| IE | Peso | Qué exige el nivel «Muy buen desempeño» | Evidencia en el informe | Estado |
|---|---|---|---|---|
| IE1 | 12 % | Identificar con claridad y precisión el cumplimiento legal y normativo, explicando su rol en el proceso de desarrollo, con ejemplos pertinentes | §1.3 (p. 4–5): tabla de 6 normas con ejemplo en Atlas y tabla del cumplimiento **en cada fase del ciclo de vida**; §2.1 requerimientos con fundamento normativo | Cumple |
| IE3 | 14 % | Importancia de la calidad, la seguridad y el cumplimiento legal, con ejemplos y lenguaje técnico | §1.3 (p. 5): relación calidad → vulnerabilidad → incumplimiento legal con el caso del control de roles; modelo ISO/IEC 25010 | Cumple |
| IE5 | 19 % | Clasificar y describir **todos** los tipos de prueba, justificando propósito y aplicación | §3.2 (p. 8–9): clasificación por objetivo, técnica, ejecución y nivel; tabla de 9 tipos con propósito, origen, casos y herramienta | Cumple |
| IE7 | **24 %** | Plan con introducción, alcance, objetivos, estrategia, recursos y cronograma, con coherencia y vinculación a requerimientos y normas | §3.1 (introducción, alcance, objetivos, estrategia, cobertura 42/42), §3.4 criterios, §3.5 recursos y cronograma, §3.6 reajustes, Anexo A (trazabilidad) | Cumple: reajustado con el ERS v2.0 (§3.6 y §1.5) |
| IE9 | 19 % | Enfoques y herramientas de seguridad, función en la detección de vulnerabilidades, con ejemplos | §3.3 (p. 10): 7 herramientas con enfoque, qué detecta, **ejemplo real en Atlas** y norma; §6.3 resultados; Figuras 5 y 6 | Cumple |
| IE11 | 12 % | Analizar planes de mantenimiento relacionados con la continuidad de calidad, seguridad y cumplimiento en el ciclo de vida | §7.2 (p. 30–32): 5 tipos con frecuencia, control y estándar; análisis por dimensión; fases del ciclo de vida; roles; evaluación de fortalezas y limitaciones | Cumple con reserva: plazos, RPO y RTO son propuestas del equipo |

## 4. Contenidos obligatorios de la presentación

| # | Contenido exigido | Láminas | Orador | Minutos |
|---|---|---|---|---|
| 1 | Introducción | 1–2 | Integrante 1 | 0:00–1:15 |
| 2 | Reajustes en la estrategia y enfoque del plan | 3 | Integrante 1 | 1:15–3:15 |
| 3 | Reajustes de las pruebas efectuadas | 4–7 | Integrantes 2 y 3 | 3:15–7:40 |
| 4 | Incidentes funcionales, no funcionales, normativos y legales | 8–9 | Integrante 3 | 7:40–8:55 |
| 5 | Resumen de las propuestas de mejora | 10–11 | Integrante 3 | 8:55–9:45 |
| 6 | Conclusión de calidad, seguridad y cumplimiento normativo | 12 | Integrante 3 | 9:45–10:00 |

La lámina 13 es la ronda de 5 minutos de preguntas. Duración total de la exposición: 10 minutos, el máximo permitido; los tres integrantes hablan.

## 5. Indicadores de la presentación (individual, 32 %)

| IE | Peso | Qué exige | Dónde se cubre | Estado |
|---|---|---|---|---|
| IE2 | 12 % | Rol de la calidad en el desarrollo, relación con el éxito del proyecto, ejemplos y lenguaje técnico | Lámina 2 y notas; documento de defensa, preguntas 1 a 3 | Cumple |
| IE4 | 14 % | Estrategia de pruebas con justificación de seguridad y normativa, con ejemplos | Lámina 3 (antes/ahora, por qué seguridad primero) y preguntas 4 a 6 | Cumple |
| IE6 | 19 % | Tipos de prueba, su **origen** e **impacto**, con ejemplos | Lámina 4 (tabla con origen, impacto y ejemplo en Atlas) y preguntas 7 a 10 | Cumple |
| IE8 | **24 %** | Proceso de ejecución con lógica, secuencia y **trazabilidad** con los requerimientos | Láminas 7 y 8 (cadena requerimiento → caso → ejecución → evidencia → incidente) y tabla de trazabilidad del documento de defensa | Cumple |
| IE10 | 19 % | Enfoques y herramientas de seguridad: finalidad y relevancia | Láminas 5 y 6 (SAST, DAST, SCA, secretos, carga; diagrama del pipeline) y preguntas 15 a 18 | Cumple |
| IE12 | 12 % | Elementos del plan de mantenimiento relacionados con estándares y buenas prácticas | **Lámina 11 dedicada** (5 tipos con estándar) y preguntas sobre mantenimiento | Cumple con reserva: son plazos propuestos |

Lo que la rúbrica premia en la presentación y que el material no puede asegurar por sí solo: fluidez, dominio sin leer, ejemplos propios y respuestas a preguntas de cualquier parte. Eso se prepara con ensayo.

## 6. Qué se corrigió durante esta auditoría

- Se agregó el análisis del cumplimiento por fase del ciclo de vida y la importancia de calidad, seguridad y cumplimiento (IE1, IE3).
- Se agregó la clasificación de las pruebas por objetivo, técnica, ejecución y nivel (IE5), y una introducción y vinculación con los requerimientos al plan (IE7).
- La tabla de herramientas ahora incluye un ejemplo real de Atlas por herramienta (IE9).
- Se diseñaron y ejecutaron 3 **casos nuevos** (la pauta pide «nuevos casos»): migración de contraseñas, JWT_SECRET obligatorio y contenedores sin root; los 3 aprobados.
- El plan de mantenimiento pasó de una tabla a un análisis con dimensiones, fases del ciclo de vida, roles y evaluación (IE11), y tiene una lámina propia (IE12).
- Se agregaron fragmentos de código reales a los anexos y las mejoras M11 (pruebas unitarias) y M12 (encadenar la publicación al gate).
- **Se corrigió una afirmación incorrecta:** el gate no bloquea hoy la publicación de imágenes, porque `ci-cd.yml` es independiente de `devsecops.yml`. Informe, diagrama, presentación y defensa lo dicen ahora con exactitud.

## 7. Brechas que siguen abiertas

| Brecha | Impacto en la rúbrica | Qué hace falta |
|---|---|---|
| `CodigoFuenteETA.zip` no publicado en AVA | Apartado 5; IE8. El docente podría esperar la versión con los cambios | El equipo decidió usar `CodigoFuenteA`; está declarado en §5.3 y en las limitaciones. Los casos del ERS v2.0 miden los cambios y salen como hallazgos. Si el docente lo publica, se vuelve a ejecutar |
| Número de grupo en el nombre del PDF | Aspectos formales (nombre del PDF) | Decisión del equipo: se entrega sin número; si el docente lo exige, renombrar el archivo |
| SonarQube no repetido; PT-USAB-002, 003 y PT-COMP-002 sin ejecutar | Apartado 6 | Opcional; están declarados como limitaciones |
| Pruebas con adultos mayores reales | PT-USAB-001 queda «no evaluado» en un criterio | No disponible; declarado |
| Ensayo cronometrado con los tres | IE2 a IE12 (nota individual) | 10 min + 5 min de preguntas, con cronómetro |

## 8. Incorporación del ERS v2.0

El ERS v2.0 (24-jun-2026) se recibió después de la primera auditoría. Se incorporó así: sección 1.5 del informe con los 5 cambios y la arquitectura actualizada; clasificación de requerimientos actualizada (RF-1.3 nuevo, RF-5.5 retirado, NFR-USAB-4 modificado); reajustes del plan; casos PT-FUNC-012 (RF-1.3), PT-FUNC-013 (RF-5.2) y PT-USAB-004 (NFR-USAB-4) ejecutados sobre `CodigoFuenteA` (los tres Fallidos, hallazgos); mejoras M13, M14 y M15; y los cambios reflejados en la presentación y el documento de defensa. Detalle de la comparación con la v1.1: `ERS_v2_cambios.md`.

## Segunda revisión de los archivos a subir (13-dic)

Fallas encontradas en la versión anterior y corregidas:

- El cuerpo salía a 10,6 pt y los títulos a 13,4 pt porque Chrome reducía la página. Ahora miden 11 y 14 pt, con márgenes de 2,54 cm.
- El cronograma decía que se incorporó código fuente del ET, que no se publicó.
- El informe tenía una nota interna sobre verificar la vigencia de la Ley 21.719. La vigencia se postergó al 15-oct-2027 (Ley 21.855).
- La conclusión y la lámina de incidentes no coincidían con el resto (accesibilidad y nginx), y las mejoras previas a operar diferían entre informe y láminas.
- El documento de defensa que se subía era la hoja de estudio. Se reemplazó por un documento formal (`Defensa/documento_presentacion.md`); las preguntas y respuestas quedan solo para el equipo.
