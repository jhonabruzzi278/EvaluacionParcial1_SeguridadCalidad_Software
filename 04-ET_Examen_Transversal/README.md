# ET — Examen Transversal · ISY1102-003V

Seguridad y Calidad en el Desarrollo de Software · **40 % de la nota semestral**

| | |
|---|---|
| **Modalidad** | Encargo y presentación, **grupal**, 15 minutos de exposición |
| **Fecha** | Jueves 17 de diciembre de 2026 |
| **Horario** | 19:00 – 22:30 hrs |
| **Sala** | LPC-1 |
| **Plazo de entrega de insumos** | 17-12-2026, 23:59 hrs |

*Fuente: aviso del docente. La pauta de evaluación del ET todavía no está en el repo: guardarla aquí como `Pauta_ET.pdf` y revisar sus indicadores antes de armar los insumos.*

## Insumos a entregar

| # | Insumo | Carpeta | Estado |
|---|---|---|---|
| 1 | Presentación PPT | `Presentacion/` | ⬜ pendiente |
| 2 | Informe de ejecución actualizada del plan de pruebas | `Informe_Ejecucion_Actualizada/` | ⬜ pendiente |
| 3 | Documento de presentación o defensa del plan de pruebas efectuado | `Defensa/` | ⬜ pendiente |

## Qué se puede reutilizar

- **Plan de pruebas:** `../00-Comun/Matrices/matriz_trazabilidad.md` (30 casos, 42 requerimientos).
- **Ejecución anterior (EP3):** `../02-EP3_Informe/Evidencias/` y `../02-EP3_Informe/Entrega/EP3_ISY1102_Informe_Atlas.docx` (10 casos priorizados: 1 aprobado, 9 fallidos, 12 incidentes).
- **Scripts y herramientas:** `../00-Comun/Herramientas/` (ejecutar_api/ui/dis, k6, SonarQube, ZAP, etc.).
- **Guion y estructura de defensa:** `../03-EP4_Presentacion/guion_defensa.md`.

## Ojo al re-ejecutar las pruebas

Los scripts de `00-Comun/Herramientas/ejecucion/` escriben en `02-EP3_Informe/Evidencias/ejecucion/`. Si se vuelven a correr para el ET **sobrescriben la evidencia de EP3**. Antes de re-ejecutar, apuntar la salida a una carpeta propia del ET (p. ej. `Informe_Ejecucion_Actualizada/evidencias/`) o hacer un respaldo.
