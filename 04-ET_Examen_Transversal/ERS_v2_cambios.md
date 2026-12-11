# ERS de Atlas v2.0 (24-jun-2026): qué cambió respecto de la v1.1

Documento: `00-Comun/ERS/ERS_Atlas_v2.0_384771415.pdf` (CreaLab SpA, autor Sebastián Rojas). Historial: v1.0 (01-04-2026), v1.1 (13-04-2026), **v2.0 (24-06-2026): «se modifica alcance y por ende se adaptan los requerimientos acordes a nuevas decisiones del área de negocios»**.
La v1.1 es `00-Comun/ERS/SRS_Atlas_384735328.pdf`, base de los 30 casos de EP3. Comparación palabra por palabra de ambos PDF (13 páginas cada uno): los cambios son estos y no hay otros.

| # | Cambio | Dónde en la v2.0 | Requerimiento | Efecto en el plan de pruebas |
|---|---|---|---|---|
| 1 | **Nuevo:** bloqueo temporal tras N intentos fallidos de inicio de sesión. Criterio: bloqueo tras **5 intentos fallidos por 15 minutos** | §3.2 RF-1.3 | RF-1.3 | Caso nuevo (p. ej. PT-FUNC-012). Hoy PT-SEG-005 solo registra que no hay límite de intentos |
| 2 | **Modificado:** de «un documento» a **múltiples documentos por contrato** (PDF, DOC, PPT, JPG, PNG) | §3.2 RF-5.2; §2.2 | RF-5.2 | Ajustar PT-FUNC-001: adjuntar y descargar varios archivos por contrato |
| 3 | **Eliminado como requisito:** enlace para compartir el documento (RF-5.5). **Aparece como funcionalidad**: «compartir y gestionar el acceso a documentos de un contrato mediante invitación» | §2.2 (RF-5.5 ya no existe) | ex RF-5.5 | PT-FUNC-009 deja de medir el enlace; probar la invitación si el ET la implementa |
| 4 | **Modificado:** NFR-USAB-4 pasa de «flujo clientes → contratos» a **validaciones directas en los campos, con errores visibles que eviten equivocaciones** | §3.3.3 | NFR-USAB-4 | PT-USAB-002 cambia de foco; se complementa con PT-FUNC-007 (validaciones) |
| 5 | **Quitado** «backups» de la lista de seguridad de §2.2 (NFR-SEG-7 sigue exigiendo respaldo y recuperación) | §2.2 | — | Sin cambio en PT-DIS-001 |

Sin cambios: stack (React 19.1.1, Express 4.19.2, PostgreSQL), política de contraseñas por defecto (12 caracteres con mayúscula, minúscula, número y símbolo), TLS obligatorio, RB-1 a RB-5 y el resto de los RF y NFR.

**Conteo:** los requerimientos siguen sumando 42 (17 funcionales, 20 no funcionales, 5 reglas de negocio): se suma RF-1.3 y se retira RF-5.5.

## Qué tiene hoy nuestro `CodigoFuenteA` frente a la v2.0

| Requerimiento nuevo o modificado | ¿Lo implementa `CodigoFuenteA`? | Cómo se comprobó |
|---|---|---|
| RF-1.3 bloqueo tras 5 intentos | **No** | Sin lógica de intentos en `BACKEND/src`; PT-SEG-005: un solo `401`, sin `429` ni bloqueo |
| RF-5.2 múltiples documentos por contrato | **No** | `contracts.js` usa `upload.single("file")` (un archivo) |
| NFR-USAB-4 validaciones directas en campos | **No** | PT-USAB-004: 0 campos con mensaje de error o `aria-invalid`; solo avisos generales y burbujas nativas del navegador |

**Casos creados:** PT-FUNC-012 (RF-1.3) y PT-FUNC-013 (RF-5.2), programados en `00-Comun/Herramientas/ejecucion/ejecutar_ers2.py`, y PT-USAB-004 (NFR-USAB-4), diseñado. Los tres se ejecutaron sobre `CodigoFuenteA` y resultan Fallidos: son hallazgos de conformidad con el ERS v2.0 (mejoras M13, M14 y M15).

La guía del docente menciona un `CodigoFuenteETA.zip`, pero no está publicado en AVA. El equipo decidió usar `CodigoFuenteA` y el informe lo declara (sección 5.3).
