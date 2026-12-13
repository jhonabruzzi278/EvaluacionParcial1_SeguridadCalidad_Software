# Documento de defensa del plan de pruebas — Atlas (ET)

**ISY1102-003V · Evaluación Final Transversal · 17-dic-2026, 19:00, sala LPC-1**
Integrantes: Victor Silva · Jonathan Guerra · Darlette Morales

## 1. Reglas de la presentación

- **10 minutos por grupo + 5 minutos de preguntas del docente.** Participan los tres en la exposición y en la ronda de preguntas.
- **La nota de la presentación (32 % del ET) es individual:** depende de cómo expone y responde cada uno. Los tres deben dominar todo el flujo, no solo su tercio.
- Contenidos obligatorios, en este orden: introducción, reajustes en la estrategia, reajustes de las pruebas, incidentes (funcionales, no funcionales, normativos y legales), propuestas de mejora y conclusión.

## 2. Guion cronometrado (13 láminas)

| Min | Lámina | Orador | Qué decir | IE |
|---|---|---|---|---|
| 0:00–0:15 | 1 Portada | Victor | Presentarse, anunciar la estructura. | — |
| 0:15–1:15 | 2 Introducción | Victor | Atlas (CreaLab) guarda RUT, direcciones, contratos y datos financieros de clientes de pymes. La calidad no es una etapa final: es seguridad, fiabilidad, eficiencia, usabilidad y compatibilidad en todo el ciclo. Ejemplo: contraseñas en texto plano = incumplir el art. 11 de la Ley 19.628. | IE2 |
| 1:15–3:15 | 3 Estrategia | Victor | Qué cambió frente a EP3: regresión de los 12 incidentes, ejecución automatizada y gate. Estrategia basada en riesgo: P1 = autenticación, roles, aislamiento y sesión, porque comprometen datos personales. Cada caso nace de un requerimiento y una norma. | IE4 |
| 3:15–5:00 | 4 Tipos de prueba | Jonathan | Para cada tipo: origen (requerimiento o norma) e impacto si falla. Distinguir hallazgo estático (hipótesis) de vulnerabilidad confirmada. | IE6 |
| 5:00–6:00 | 5 Herramientas | Jonathan | Cada herramienta responde una pregunta: Gitleaks (¿secretos?), Semgrep y SonarQube (¿patrones inseguros?), Trivy (¿dependencias con CVE?), ZAP (¿qué se ve mal desde afuera?), scripts de API (RBAC, IDOR, JWT), k6 (carga). Son complementarias. | IE10 |
| 6:00–6:40 | 6 Diagrama | Jonathan | Pipeline: secretos → SAST → SCA → entorno efímero → API → DAST → carga → gate. Si falla un caso P1 el gate rechaza el cambio (código 1); hoy la publicación de imágenes no depende de él, y encadenarla es la mejora M12. | IE10 |
| 6:40–7:40 | 7 Trazabilidad | Darlette | Una cadena completa: NFR-SEG-4 / RB-4 → PT-SEG-002 → el editor intenta 7 escrituras → EP3: 6 de 7 exitosas; ET: 0 de 7 (403) → evidencia → INC-01 cerrado → OWASP A01. Mostrar también un caso que falla (PT-SEG-003). | IE8 |
| 7:40–8:15 | 8 Resultados | Darlette | 30 casos: EP3 7 aprobados, 20 fallidos, 3 no ejecutados; ET 11, 16 y 3. Gate aprobado: los 4 críticos pasaron. Aclarar los 3 no ejecutados (requieren personas u otros navegadores). | IE8 |
| 8:15–8:55 | 9 Incidentes | Darlette | Agrupar: funcionales, no funcionales, seguridad, normativos y legales. Cerrados: INC-01 a 04 y 08. Abiertos: archivos, retardo de 4 s, TLS, cifrado de datos bancarios, cabeceras. Nuevo: nginx (ZAP). | IE4 / IE8 |
| 8:55–9:20 | 10 Mejoras | Darlette | M1 a M5 y M13 (prioridad alta) con su incidente y su norma; M11 pruebas unitarias (Atlas no tiene) y M12 encadenar la publicación al gate. | IE12 |
| 9:20–9:45 | 11 Plan de mantenimiento | Darlette | Cuatro tipos según ISO/IEC 14764: correctivo (críticos en 48 h con regresión), preventivo (Dependabot y escaneos en cada push), adaptativo (Ley 21.719) y perfectivo; respaldo diario con restauración probada (ISO 27001 A.8.13). Se mide con tiempo de remediación y vulnerabilidades abiertas. Los plazos son propuestas del equipo. | IE12 |
| 9:45–10:00 | 12 Conclusión | Darlette | Los 4 críticos cerrados y verificados; aún no apto para datos reales sin TLS, cifrado y cabeceras: liberación condicionada. | IE2 / IE4 |
| 10:00–15:00 | 13 Preguntas | Quien reciba la pregunta | Responder en 30–45 s; si es de otra parte, igual se responde. | todos |

Las notas del orador están dentro del PowerPoint (vista «Notas»).

## 3. Cadenas de trazabilidad para tener a mano

| Requerimiento | Caso | Qué se ejecutó | Resultado EP3 → ET | Incidente | Norma |
|---|---|---|---|---|---|
| NFR-SEG-4, RB-4 | PT-SEG-002 | Editor intenta 7 escrituras; se revisa el rol en el JWT | 6 de 7 exitosas → 0 de 7 (403) | INC-01 cerrado | OWASP A01 |
| NFR-SEG-2 | PT-SEG-001 | Hashes en la BD; alta con contraseña débil, sin símbolo y conforme | texto plano → 6/6 bcrypt; política aplicada | INC-02 cerrado | Ley 19.628 art. 11 |
| RB-2 | PT-SEG-009 | Administrador de la empresa B intenta 9 accesos a la empresa A | accesibles → 0 de 9 | INC-03 cerrado | OWASP A01 |
| NFR-SEG-9 | PT-SEG-008 | Token firmado con el secreto por defecto publicado | aceptado → rechazado (401) | INC-04 cerrado | OWASP A07 |
| NFR-PERF-1 | PT-PERF-001 | k6, 20 usuarios, 2 min | p95 4,0 s → 4,14 s (sigue fallando) | INC-07 abierto | ISO/IEC 25010 |
| NFR-SEG-2 (migración) | PT-NEW-001 | Usuario con contraseña en texto plano; reinicio del backend; hash e inicio de sesión | texto plano → hash bcrypt, el administrador no cambia, login 200 | INC-02 (regresión) | Ley 19.628 art. 11 |
| NFR-SEG-9 | PT-NEW-002 | Backend sin secreto, con secreto corto y prohibido, y con uno robusto | los tres primeros no arrancan; el robusto sí | INC-04 (regresión) | OWASP A07 |
| RF-1.3 (ERS v2.0) | PT-FUNC-012 | 5 inicios de sesión incorrectos y un sexto con la contraseña correcta | se espera bloqueo; el sistema responde 200 (no implementa RF-1.3) | M13 | OWASP A07 |
| RF-5.2 (ERS v2.0) | PT-FUNC-013 | Contrato con dos archivos en la misma solicitud | se esperan 2 documentos; el sistema responde 500 | M14 | RF-5.2 |
| NFR-USAB-4 (ERS v2.0) | PT-USAB-004 | Formularios de registro y cliente con datos inválidos | se esperan errores por campo; hay 0 campos con mensaje o aria-invalid, solo avisos generales | M15 | WCAG 3.3.1; Ley 20.422 |
| NFR-SEG-1 | PT-SEG-003 | Petición HTTP y HTTPS al frontend y a la API | sin TLS → sin TLS | abierto | Ley 19.628 art. 11 |

## 4. Preguntas probables y respuestas cortas

**Introducción y rol de la calidad (IE2)**

1. *¿Qué aporta la calidad al éxito del proyecto?* Evita costos de corregir tarde, protege datos de clientes y reduce el riesgo legal. En Atlas, el defecto de contraseñas en texto plano habría significado una infracción del deber de cuidado de la Ley 19.628.
2. *¿Qué diferencia hay entre calidad y seguridad?* La seguridad es una característica de calidad (ISO/IEC 25010) junto con fiabilidad, eficiencia, usabilidad, compatibilidad y mantenibilidad.
3. *¿Por qué el cumplimiento legal es parte del proceso y no un trámite final?* Porque de las normas salen requerimientos verificables (hashing, cifrado, accesibilidad) que se prueban en cada cambio.

**Estrategia (IE4)**

4. *¿Qué cambió en la estrategia respecto de EP3?* Regresión de los 12 incidentes, automatización completa y un criterio de salida (gate) que rechaza el cambio si un caso P1 falla.
5. *¿Por qué esos cuatro casos son P1?* Porque cubren autenticación, autorización, aislamiento entre empresas y sesión: si fallan, un tercero puede ver o alterar datos personales.
6. *El gate está aprobado y hay 16 casos fallidos: ¿se puede liberar?* El gate solo mide los riesgos críticos. Se recomienda una liberación condicionada: antes de operar con datos reales hay que resolver TLS, cifrado en reposo, cabeceras de seguridad y validación de archivos.

**Tipos de prueba (IE6)**

7. *¿Qué diferencia hay entre pruebas funcionales y no funcionales?* Las funcionales verifican qué hace el sistema (flujos, validaciones, reglas); las no funcionales, cómo lo hace (seguridad, rendimiento, usabilidad, compatibilidad, disponibilidad).
8. *¿Qué es una prueba de regresión y cuál usaron?* Volver a ejecutar casos para confirmar que un defecto corregido no reaparece; usamos los casos de los incidentes INC-01 a 12.
9. *¿Cuál es el origen y el impacto de PT-PERF-001?* Origen: NFR-PERF-1 (CRUD < 300 ms). Impacto: con p95 de 4 s los usuarios perciben el sistema como lento; la causa es un retardo artificial en el código.
10. *¿Qué diferencia hay entre carga y estrés?* Carga: comportamiento con el uso esperado (20 usuarios). Estrés: con carga máxima o superior (200 usuarios); el sistema procesó 32.602 peticiones con 0 % de fallos.

**Ejecución y trazabilidad (IE8)**

11. *Explique la cadena completa de un caso.* Requerimiento → caso → entrada → resultado esperado y obtenido → evidencia → incidente → norma (tabla de la sección 3).
12. *Un caso falló: ¿es defecto del sistema o de la prueba?* Se revisa la evidencia y el arnés. Ejemplo: PT-SEG-008 se ajustó para medir el ataque real (firmar con el secreto por defecto publicado) y no el secreto vigente; el cambio quedó versionado.
13. *¿Qué no se probó y por qué?* PT-USAB-002 y 003 (requieren adultos mayores reales) y PT-COMP-002 (otros navegadores) no se ejecutaron; SonarQube no se repitió. No ejecutado no se informa como aprobado.
14. *¿Cómo se garantiza que la ejecución es repetible?* Base reiniciada al estado semilla entre tandas, secretos generados por ejecución, scripts versionados y pipeline en CI.

**Herramientas de seguridad (IE10)**

15. *¿Diferencia entre SAST, DAST y SCA?* SAST analiza el código sin ejecutarlo (Semgrep, SonarQube); DAST ataca el sistema en ejecución (ZAP, scripts); SCA revisa dependencias e imágenes (Trivy).
16. *¿Qué diferencia hay entre un hallazgo estático y una vulnerabilidad confirmada?* El hallazgo estático es una hipótesis (puede ser falso positivo); se confirma con una prueba dinámica que demuestre la explotación.
17. *¿Qué encontró ZAP y cómo lo interpretan?* Una alerta alta sobre la versión de nginx y alertas medias de cabeceras y CORS. La del nginx se deduce de la cabecera `Server` y puede tener correcciones retroportadas; se contrasta con el aviso del proveedor y se mitiga ocultando la versión.
18. *¿Por qué Gitleaks, Semgrep y Trivy dan 0 y aun así hay fallos?* Porque esos escáneres miran código y dependencias; los fallos restantes son de configuración y comportamiento en ejecución (TLS, cabeceras, validación de archivos).

**Casos nuevos y automatización**

19. *¿Qué casos nuevos diseñaron y por qué?* PT-NEW-001 (migración de contraseñas legadas a bcrypt), PT-NEW-002 (el backend no arranca sin un JWT_SECRET robusto) y PT-NEW-003 (contenedores sin root). Verifican controles que no existían en EP3; los tres resultaron aprobados.
20. *¿El gate bloquea la publicación?* Hoy el gate hace fallar el job de DevSecOps y rechaza el cambio, pero el workflow que publica las imágenes es independiente. Por eso proponemos la mejora M12: encadenar la publicación al gate y exigirlo como verificación obligatoria en `main`.
21. *¿Por qué no hay pruebas unitarias?* El código de Atlas que se evalúa no las incluye (su `package.json` solo define `start` y `dev`); nuestras pruebas son de sistema y aceptación. La mejora M11 propone incorporarlas.

**ERS v2.0**

*¿Qué cambió en el ERS v2.0 y cómo lo probaron?* La versión 2.0 del 24 de junio de 2026 agrega el bloqueo temporal tras 5 intentos fallidos (RF-1.3), permite varios documentos por contrato (RF-5.2), elimina el requerimiento del enlace compartido (RF-5.5) y cambia NFR-USAB-4 a validaciones directas en los campos. Diseñamos y ejecutamos PT-FUNC-012, PT-FUNC-013 y PT-USAB-004 sobre la versión disponible de Atlas; los tres salen Fallidos porque esa versión no implementa los requerimientos nuevos, y por eso son hallazgos del sistema y no errores de la prueba. Derivan en las mejoras M13, M14 y M15.

*¿Con qué versión de Atlas hicieron la iteración?* Con `CodigoFuenteA` en su versión corregida: es el código disponible para el grupo, porque en AVA se publicaron las pautas, el ERS del Caso A y la guía Docker, pero no un archivo de código distinto. Lo declaramos en el informe (sección 5.3 y limitaciones).

**Plan de mantenimiento (IE12)**

22. *¿Qué incluye su plan de mantenimiento?* Cuatro tipos (ISO/IEC 14764): correctivo (críticos en 48 h con caso de regresión), preventivo (Dependabot, escaneos en cada push, rotación de secretos), adaptativo (cambios normativos como la Ley 21.719) y perfectivo (rendimiento y accesibilidad), más respaldo diario con restauración probada.
23. *¿Qué estándares respaldan el plan?* ISO/IEC 14764 y 12207 (mantenimiento y ciclo de vida), ISO 27001:2022 A.8.8 (vulnerabilidades), A.8.13 (respaldo), A.8.32 (cambios), y NFR-DIS-1 y 2 del ERS.
24. *¿Cómo miden que el mantenimiento funciona?* Tiempo de remediación por criticidad, vulnerabilidades abiertas por severidad, porcentaje de casos aprobados y resultado de la restauración mensual.
25. *¿Qué pasa con la disponibilidad del 99,5 %?* Son 3,6 horas de indisponibilidad al mes; se verificó el mecanismo de recuperación (reinicio, respaldo y restauración con conteos idénticos) pero no se puede medir la disponibilidad mensual en una ejecución puntual.

**Normativa**

26. *¿Qué norma chilena aplica a los datos bancarios?* Ley 19.628 art. 11 (deber de cuidado), que es la vigente. La Ley 21.719 la modifica, pero la Ley 21.855 postergó su entrada en vigor al 15 de octubre de 2027. Hoy el número de cuenta es legible en la base: queda como mejora M2.
27. *¿Qué límites éticos tuvieron las pruebas?* Solo el entorno Docker local, con datos ficticios, sin explotar nada fuera del alcance (Ley 21.459).

## 5. Datos para memorizar

- 30 casos · 42 requerimientos · 100 % de cobertura de diseño.
- EP3: 7 aprobados, 20 fallidos, 3 no ejecutados. ET: **11 aprobados, 16 fallidos, 3 no ejecutados**. Con los 3 casos nuevos de las correcciones (aprobados) y los 3 del ERS v2.0 (fallidos): **36 casos, 14 aprobados, 19 fallidos, 3 no ejecutados**.
- 4 críticos cerrados: INC-01 (roles), INC-02 (contraseñas), INC-03 (aislamiento), INC-04 (secreto JWT).
- Semgrep 2 → 0 · Trivy 15 → 0 · Gitleaks 0 · ZAP: 1 alta (nginx), 5 medias.
- Interfaz: Lighthouse accesibilidad 89 a 96 (umbral 90), menú móvil de 239 px, 52 de 75 elementos < 44 px.
- k6: GET /clientes p95 4,14 s (umbral 300 ms) · 200 usuarios: 32.602 peticiones, 0 % de fallos.
- ERS v2.0: RF-1.3 (bloqueo tras 5 intentos, 15 min) y RF-5.2 (varios documentos) nuevos; RF-5.5 eliminado.
- Gate: antes RECHAZADO, ahora APROBADO.

## 6. Errores a evitar

- Decir «se explotó» sobre algo que solo se leyó en el código.
- Presentar solo los casos aprobados o esconder los no ejecutados.
- Memorizar sin saber el origen de cada requerimiento.
- Citar una ley como vigente sin haber verificado su entrada en vigor.
- Pasar de los 10 minutos: ensayar con cronómetro.

## 7. Lista de verificación antes de entrar a la sala

- [ ] PPT, informe en PDF (`ET_003V_GRUPO_X.pdf`) y este documento subidos a AVA antes de las 23:59.
- [ ] Atlas levantado en el equipo (`docker compose up -d`), frontend, `/docs` y una sesión de administrador abiertos como respaldo de demostración.
- [ ] Capturas de las evidencias a mano por si falla la red o Docker.
- [ ] Reparto de las láminas confirmado y ensayo completo con cronómetro (10 min).
- [ ] Cada integrante repasó las preguntas de la sección 4.
