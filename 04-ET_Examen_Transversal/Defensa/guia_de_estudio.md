# Guía de estudio — Examen Transversal Atlas

**Jueves 17-dic-2026, 19:00, sala LPC-1.** 10 minutos de exposición y 5 de preguntas.

La presentación vale 32 % y la nota es **individual**. El informe vale 8 % y es grupal. Las preguntas pueden ser de cualquier parte, así que todos estudian todo.

## 1. Quién expone qué (propuesta)

| Persona | Láminas | Tiempo | Tema |
|---|---|---|---|
| Victor Silva | 1 a 3 | 0:00 – 3:15 | Portada, introducción y estrategia |
| Jonathan Guerra | 4 a 6 | 3:15 – 6:40 | Tipos de prueba, herramientas y diagrama |
| Darlette Morales | 7 a 13 | 6:40 – 10:00 | Trazabilidad, resultados, incidentes, mejoras, mantenimiento y conclusión |

El texto de cada lámina está en las **notas del orador** del PowerPoint.

## 2. En qué orden estudiar

1. El PowerPoint completo, con las notas.
2. El documento de defensa: las preguntas de la sección 4 y las cadenas de la sección 3.
3. El informe: secciones 5 a 8 (ejecución, resultados, mejoras y conclusiones).

## 3. La idea en cinco frases

- Atlas es una plataforma de CreaLab para que las pymes administren clientes y contratos; guarda datos personales y bancarios.
- En EP3 encontramos 4 incidentes críticos: contraseñas en texto plano, roles sin control en el backend, acceso entre empresas y un secreto JWT por defecto.
- Los 4 quedaron corregidos y verificados con pruebas de regresión.
- Aún no está listo para datos reales: falta TLS, cifrar los datos bancarios, cabeceras de seguridad y validar archivos.
- El ERS v2.0 pide funciones que la versión evaluada no tiene: bloqueo tras 5 intentos, varios documentos por contrato y errores por campo.

## 4. Cifras para memorizar

| Dato | Valor |
|---|---|
| Plan base: EP3 | 7 aprobados, 20 fallidos, 3 no ejecutados |
| Plan base: ET (30 casos) | 11 aprobados, 16 fallidos, 3 no ejecutados |
| Total con casos nuevos (36) | 14 aprobados, 19 fallidos, 3 no ejecutados |
| Gate de calidad | antes RECHAZADO, ahora APROBADO |
| Semgrep / Trivy / Gitleaks | 2 a 0 / 15 a 0 / 0 |
| ZAP | 1 alerta alta (versión de nginx) y 5 medias |
| Rendimiento | p95 de 4,14 s contra un máximo de 300 ms |
| Estrés | 200 usuarios, 32.602 peticiones, 0 % de fallos |

## 5. Preparación por persona

**Victor:** por qué la calidad importa en Atlas; qué cambió en la estrategia respecto de EP3; qué es un caso P1 y por qué bloquea la liberación.

**Jonathan:** diferencia entre pruebas funcionales y no funcionales; SAST, DAST y SCA con un ejemplo de cada uno; las etapas del pipeline. Hoy el gate no detiene la publicación de imágenes: es la mejora M12.

**Darlette:** la cadena requerimiento → caso → ejecución → evidencia → incidente → norma; incidentes cerrados y abiertos; mejoras prioritarias; los cuatro tipos de mantenimiento.

## 6. Preguntas que no pueden fallar

- **¿Qué versión de Atlas probaron?** La del semestre (`CodigoFuenteA`) con nuestras correcciones, porque en AVA no se publicó otro código.
- **Si el gate está aprobado, ¿se puede liberar?** No sin condiciones: el gate solo mide los riesgos críticos.
- **¿Por qué hay casos sin ejecutar?** Dos requieren adultos mayores reales y uno requiere otros navegadores. No ejecutado no es aprobado.
- **¿Está vigente la Ley 21.719?** Todavía no: se postergó al 15 de octubre de 2027 (Ley 21.855). Hoy rige la Ley 19.628.
- **¿Por qué los casos del ERS v2.0 fallan?** Porque la versión evaluada no implementa esos requerimientos; son hallazgos.

Ante una pregunta que no sepan, respondan lo que sí se probó y dónde está la evidencia. No inventen cifras.
