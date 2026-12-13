:::portada
# Duoc UC
ISY1102 — Seguridad y Calidad en el Desarrollo de Software
# Documento de presentación y defensa del plan de pruebas efectuado
Sistema Atlas — Evaluación Final Transversal

| Dato | Detalle |
|---|---|
| Integrantes | Victor Silva · Jonathan Guerra · Darlette Morales |
| Carrera | Ingeniería en Informática |
| Sección | 003V |
| Docente | Cristian Eduardo Medina Cespedes |
| Fecha | 17 de diciembre de 2026 |
:::

## 1. Introducción

Atlas es la plataforma web de CreaLab para que las pymes gestionen clientes y contratos en Chile. Almacena nombre, RUT, dirección, contratos y datos financieros, por lo que la calidad y la seguridad son condiciones para operar: un defecto de control de acceso o de almacenamiento de credenciales es a la vez una vulnerabilidad y un incumplimiento del deber de cuidado de la Ley 19.628. La calidad se evalúa con ISO/IEC 25010 durante todo el ciclo de vida.

Este documento resume la iteración efectuada sobre la versión corregida de Atlas disponible para el grupo y sobre los cambios del ERS v2.0 (24 de junio de 2026). El detalle está en el informe de ejecución.

## 2. Reajustes en la estrategia y enfoque del plan de pruebas

| Aspecto | Iteración anterior | Esta iteración |
|---|---|---|
| Regresión | No existía | Casos de regresión de los incidentes corregidos |
| Ejecución | Con apoyo manual | Automatizada y repetible |
| Criterio de salida | Sin criterio automatizado | Gate: ningún caso crítico (P1) sin aprobar |
| Requerimientos | ERS v1.1 | ERS v2.0: RF-1.3, RF-5.2 y NFR-USAB-4 |
| Dependencias y secretos | Escaneo parcial | Gitleaks, Semgrep y Trivy |

La estrategia se basa en riesgo: autenticación, roles, aislamiento entre empresas y sesión son P1 porque comprometen datos personales. Cada caso se vincula a un requerimiento del ERS y a una norma.

## 3. Reajustes de las pruebas efectuadas

### 3.1 Tipos de prueba, origen e impacto

| Tipo | Origen | Impacto si falla | Ejemplo en Atlas |
|---|---|---|---|
| Funcional | RF del ERS y reglas de negocio | El usuario no puede operar | Se acepta un ejecutable de 30 MB |
| Seguridad | NFR-SEG, OWASP Top 10 | Fuga de datos y sanciones | El editor creaba administradores |
| Regresión | Incidentes INC-01 a 12 | Reaparecen fallas corregidas | Casos P1 en cada ciclo |
| Rendimiento | NFR-PERF | Lentitud y caídas | p95 de 4,14 s frente a 300 ms |
| Usabilidad y accesibilidad | NFR-USAB, Ley 20.422 | Se excluye a adultos mayores | Menú móvil de 239 px |
| Compatibilidad | NFR-COMPAT | El sistema no se usa en algunos equipos | Contenido recortado en móvil |
| Disponibilidad y recuperación | NFR-DIS, NFR-SEG-7 | Pérdida de datos | Sin política de respaldo |

### 3.2 Enfoques y herramientas de seguridad

| Enfoque | Herramienta | Finalidad | Resultado en Atlas |
|---|---|---|---|
| Detección de secretos | Gitleaks | Hallar credenciales en el código | 0 hallazgos |
| SAST | Semgrep, SonarQube | Hallar patrones inseguros sin ejecutar | Semgrep de 2 a 0; SonarQube no se repitió |
| SCA e imágenes | Trivy | Hallar dependencias con CVE | De 15 a 0 |
| DAST | OWASP ZAP | Atacar de forma pasiva el sistema en ejecución | 1 alerta alta (por verificar) y 5 medias |
| Pruebas de API | Scripts en Python | Comprobar roles, aislamiento y sesión | Editor: 0 de 7 escrituras |
| Carga y estrés | k6 | Medir latencia y estabilidad | 200 usuarios sin fallos |

### 3.3 Controles automatizados

![Controles de seguridad automatizados](../Informe/img/diagrama_controles_automatizados.png)

Hoy el gate rechaza el cambio cuando falla un caso P1, pero la publicación de imágenes no depende de él; encadenarla es la mejora M12.

### 3.4 Ejecución y trazabilidad con los requerimientos

Secuencia: levantar el sistema con Docker, restaurar los datos semilla, ejecutar pruebas de API, carga y escáneres, consolidar resultados, evaluar el gate y registrar incidentes.

| Requerimiento | Caso | Resultado anterior y actual | Incidente | Norma |
|---|---|---|---|---|
| NFR-SEG-4, RB-4 | PT-SEG-002 | 6 de 7 escrituras; ahora 0 de 7 | INC-01 cerrado | OWASP A01 |
| NFR-SEG-2 | PT-SEG-001 | Texto plano; ahora 6 de 6 con bcrypt | INC-02 cerrado | Ley 19.628 art. 11 |
| RB-2 | PT-SEG-009 | Acceso entre empresas; ahora 0 de 9 | INC-03 cerrado | OWASP A01 |
| NFR-SEG-9 | PT-SEG-008 | Secreto por defecto aceptado; ahora rechazado | INC-04 cerrado | OWASP A07 |
| NFR-PERF-1 | PT-PERF-001 | p95 4,0 s; ahora 4,14 s | INC-07 abierto | ISO/IEC 25010 |
| NFR-SEG-1 | PT-SEG-003 | Sin TLS antes y ahora | Abierto | Ley 19.628 art. 11 |
| RF-1.3 | PT-FUNC-012 | Caso nuevo: no bloquea la cuenta | ERS-1 abierto | OWASP A07 |
| RF-5.2 | PT-FUNC-013 | Caso nuevo: error 500 con dos archivos | ERS-2 abierto | ERS v2.0 |
| NFR-USAB-4 | PT-USAB-004 | Caso nuevo: sin errores por campo | ERS-3 abierto | Ley 20.422; WCAG 3.3.1 |

### 3.5 Resultados

| Conjunto | Aprobados | Fallidos | No ejecutados |
|---|---|---|---|
| Plan base, iteración anterior (30) | 7 | 20 | 3 |
| Plan base, esta iteración (30) | 11 | 16 | 3 |
| Casos nuevos de las correcciones (3) | 3 | 0 | 0 |
| Casos del ERS v2.0 (3) | 0 | 3 | 0 |
| Total de esta iteración (36) | 14 | 19 | 3 |

Los casos no ejecutados requieren personas (PT-USAB-002 y 003) u otros navegadores (PT-COMP-002) y no se informan como aprobados.

## 4. Incidentes identificados

| Categoría | Cerrados | Abiertos |
|---|---|---|
| Funcionales | Ninguno | Archivos sin validar y en la base de datos (INC-06), sin paginación y borrado físico (INC-09), descargas sin auditar (INC-05, parcial), un solo documento por contrato (ERS-2), sesión sin revocación al salir |
| No funcionales | Ninguno | Retardo de 4 s (INC-07), accesibilidad y responsividad (INC-10), sin errores por campo (ERS-3), sin respaldo documentado |
| Seguridad | Roles (INC-01), contraseñas (INC-02), aislamiento (INC-03), secreto JWT (INC-04), credenciales por defecto (INC-08) | Sin TLS, cabeceras ausentes, CORS abierto, sin bloqueo de intentos (ERS-1), dependencias y errores de interfaz (INC-11, parcial), cabecera X-Powered-By (INC-12), nginx por verificar |
| Normativos y legales | Deber de cuidado en credenciales y control de acceso | Datos bancarios legibles y sin TLS (Ley 19.628 art. 11), sin política de privacidad (art. 4), accesibilidad insuficiente (Ley 20.422) |

## 5. Resumen de las propuestas de mejora

| # | Mejora | Norma | Prioridad |
|---|---|---|---|
| M1 | TLS 1.2 o superior, redirección HTTPS y HSTS | Ley 19.628; OWASP A02 | Alta |
| M2 | Cifrar los datos bancarios en reposo | Ley 19.628 | Alta |
| M3 | Cabeceras de seguridad y CORS restringido | OWASP A05 | Alta |
| M4 | Validar archivos, sacarlos de la base y auditar descargas | RF-5.2, 5.3 y 6.1 | Alta |
| M5 | Eliminar el retardo artificial de 4 s | ISO/IEC 25010 | Alta |
| M6 | Límite de peticiones por IP y revocación de tokens | OWASP A07 | Media |
| M7 | Paginación, borrado lógico y errores sin detalle interno | OWASP A09 | Media |
| M8 | Política de privacidad y consentimiento | Ley 19.628 art. 4 | Media |
| M9 | Corregir la accesibilidad y probar con adultos mayores | Ley 20.422; WCAG 2.1 AA | Media |
| M10 | Procedimiento de respaldo y recuperación probado | ISO 27001 A.8.13 | Media |
| M11 | Pruebas unitarias y de integración en CI | ISO 27001 A.8.29 | Media |
| M12 | Publicar imágenes solo si el gate aprueba | ISO 27001 A.8.32 | Media |
| M13 | Bloqueo de la cuenta tras 5 intentos fallidos | OWASP A07; ISO 27001 A.8.5 | Alta |
| M14 | Varios documentos por contrato | RF-5.2 | Media |
| M15 | Errores por campo en los formularios | WCAG 3.3.1; Ley 20.422 | Media |

### 5.1 Plan de mantenimiento

| Tipo | Actividad | Estándar |
|---|---|---|
| Correctivo | Críticos en 48 h y graves en 7 días, cada uno con caso de regresión | ISO/IEC 14764; ISO 27001 A.8.8 |
| Preventivo | Dependabot, escaneos en cada cambio y rotación de secretos | ISO 27001 A.8.8 y A.8.28 |
| Adaptativo | Cambios normativos (Ley 21.719, que rige desde el 15 de octubre de 2027) y de plataforma | ISO 27001 A.8.32 |
| Perfectivo | Rendimiento y accesibilidad medidos con k6, Lighthouse y axe | ISO/IEC 25010 |
| Continuidad | Respaldo diario y restauración mensual (RPO 24 h y RTO 2 h propuestos) | ISO 27001 A.8.13; NFR-DIS-1 |

## 6. Conclusión de calidad, seguridad y cumplimiento normativo

Los cuatro riesgos críticos de la iteración anterior están cerrados y verificados. La calidad mejoró (de 7 a 11 casos aprobados de 30), pero el rendimiento, la usabilidad y la compatibilidad siguen incumpliendo. El cumplimiento normativo es parcial: faltan TLS, cifrado de datos bancarios, política de privacidad y accesibilidad. Se recomienda una **liberación condicionada**: resolver M1 a M4 y M13 antes de operar con datos reales.

## Organización de la presentación

| Integrante | Contenido | Tiempo |
|---|---|---|
| Victor Silva | Introducción y estrategia | 0:00 – 3:15 |
| Jonathan Guerra | Tipos de prueba, herramientas y controles automatizados | 3:15 – 6:40 |
| Darlette Morales | Trazabilidad, resultados, incidentes, mejoras y conclusión | 6:40 – 10:00 |

Los tres integrantes responden las preguntas sobre cualquier parte del plan.
