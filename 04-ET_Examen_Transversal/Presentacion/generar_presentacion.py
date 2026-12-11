#!/usr/bin/env python3
"""Genera ET_Presentacion_Atlas.pptx (10 min + 5 min de preguntas) con notas del orador.

Estructura exigida por la pauta de presentación: 1 Introducción · 2 Reajustes de estrategia y enfoque ·
3 Reajustes de las pruebas · 4 Incidentes funcionales, no funcionales, normativos y legales ·
5 Propuestas de mejora · 6 Conclusión. Las cifras se leen de ../Evidencias/resultados_ejecucion.json.
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ET = HERE.parent
REPO = ET.parent
N = json.loads((ET / 'Evidencias/resultados_ejecucion.json').read_text(encoding='utf-8'))
O = json.loads((REPO / '02-EP3_Informe/Evidencias/ejecucion/resultados_ejecucion.json').read_text(encoding='utf-8'))
cnt = lambda d, v: sum(1 for k in d if k.startswith('PT-') and d[k].get('veredicto') == v)

TEAL, DARK, LIGHT, RED, GREEN, GREY = (RGBColor(0x0F, 0x76, 0x6E), RGBColor(0x0B, 0x3D, 0x38), RGBColor(0xE6, 0xF4, 0xF1),
                                       RGBColor(0xB9, 0x1C, 0x1C), RGBColor(0x16, 0x65, 0x34), RGBColor(0x55, 0x55, 0x55))
WHITE = RGBColor(255, 255, 255)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
N_SLIDES = 0


def txt(slide, x, y, w, h, texto, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lineas = texto if isinstance(texto, list) else [texto]
    for i, l in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = l
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, 'Arial'
        r.font.color.rgb = color
    return tb


def bullets(slide, x, y, w, h, items, size=19, gap=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        r = p.add_run()
        r.text = '•  ' + it
        r.font.size, r.font.name = Pt(size), 'Arial'
        r.font.color.rgb = DARK
    return tb


def caja(slide, x, y, w, h, titulo, cuerpo, fill=LIGHT, tcolor=TEAL, size=15):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.color.rgb = TEAL
    s.adjustments[0] = 0.06
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.15)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = titulo
    r.font.size, r.font.bold, r.font.name, r.font.color.rgb = Pt(size + 2), True, 'Arial', tcolor
    for l in (cuerpo if isinstance(cuerpo, list) else [cuerpo]):
        q = tf.add_paragraph()
        rr = q.add_run()
        rr.text = ('• ' + l) if isinstance(cuerpo, list) and len(cuerpo) > 1 else l
        rr.font.size, rr.font.name, rr.font.color.rgb = Pt(size), 'Arial', DARK
    return s


def slide(titulo, bloque, orador, notas, min_ini=None):
    global N_SLIDES
    N_SLIDES += 1
    s = prs.slides.add_slide(BLANK)
    barra = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(1.05))
    barra.fill.solid()
    barra.fill.fore_color.rgb = TEAL
    barra.line.fill.background()
    txt(s, 0.5, 0.18, 10.6, 0.8, titulo, size=28, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, 10.6, 0.22, 2.5, 0.7, [bloque, orador], size=11, color=WHITE, align=PP_ALIGN.RIGHT)
    txt(s, 0.5, 7.08, 9, 0.3, 'ISY1102-003V · ET · Atlas', size=10, color=GREY)
    txt(s, 12.2, 7.08, 0.8, 0.3, str(N_SLIDES), size=10, color=GREY, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notas
    return s


# ------------------------------------------------------------------ 1 portada
N_SLIDES += 1
s = prs.slides.add_slide(BLANK)
fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
fondo.fill.solid()
fondo.fill.fore_color.rgb = TEAL
fondo.line.fill.background()
txt(s, 0.9, 1.5, 11.5, 1.2, 'Atlas: nueva iteración de control de calidad, seguridad y cumplimiento normativo', 36, True, WHITE)
txt(s, 0.9, 3.5, 11.5, 0.6, 'Evaluación Final Transversal · ISY1102-003V Seguridad y Calidad en el Desarrollo de Software', 18, False, WHITE)
txt(s, 0.9, 4.4, 11.5, 1.4, ['Victor Silva · Jonathan Guerra · Darlette Morales', 'Ingeniería en Informática · Sección 003V', 'Docente: Cristian Eduardo Medina Cespedes · 17 de diciembre de 2026'], 16, False, WHITE)
s.notes_slide.notes_text_frame.text = ('[0:00–0:15] Presentación del grupo. Anunciar la estructura: introducción, estrategia, pruebas, incidentes, mejoras y conclusión. '
                                       'Cada integrante expone un tercio y responde preguntas de cualquier parte.')

# ------------------------------------------------------------------ 2 introducción
s = slide('1. Introducción: el sistema y por qué importa la calidad', 'Introducción', 'Integrante 1',
          '[0:15–1:15] Atlas es una plataforma de CreaLab para pymes en Chile; guarda RUT, direcciones, contratos y datos financieros. '
          'Calidad = que el sistema haga lo especificado, sea seguro, rápido y accesible; no es una etapa final. Ejemplo concreto: en la versión anterior las contraseñas '
          'estaban en texto plano; no era solo un bug, era incumplir el deber de cuidado del art. 11 de la Ley 19.628. Esta iteración repite el control sobre la versión corregida.')
bullets(s, 0.6, 1.4, 6.3, 5.4, [
    'Atlas (CreaLab): gestión de clientes y contratos para pymes en Chile',
    'Datos sensibles: nombre, RUT, dirección, contratos y datos financieros',
    '4 módulos: autenticación, clientes, contratos con PDF y auditoría',
    'Acceso desde PC, tablet y móvil; usuarios adultos mayores',
    'Arquitectura: React + nginx · API Node/Express · PostgreSQL · Docker Compose',
    'Esta iteración: versión con correcciones y controles automatizados'], size=19)
caja(s, 7.3, 1.5, 5.5, 2.5, 'Calidad (ISO/IEC 25010)', ['Seguridad, fiabilidad, eficiencia, usabilidad, compatibilidad y mantenibilidad: se verifican en todo el ciclo de vida.'], size=18)
caja(s, 7.3, 4.2, 5.5, 2.5, 'Cumplimiento legal como parte del proceso', ['Ley 19.628 (art. 11) · Ley 21.719 · Ley 21.459 · Ley 20.422', 'Ej.: contraseñas en texto plano = incumplir el deber de cuidado.'], size=18)

# ------------------------------------------------------------------ 3 estrategia
s = slide('2. Reajustes en la estrategia y enfoque del plan de pruebas', 'Estrategia', 'Integrante 1',
          '[1:15–3:15] Qué cambió respecto de EP3: (1) regresión de cada incidente corregido, (2) automatización completa y repetible, (3) un criterio de salida automático: el gate. '
          'Justificación de seguridad: Atlas maneja datos personales, por eso los casos de autenticación, autorización, aislamiento y sesión son P1 y bloquean la liberación. '
          'Justificación normativa: cada caso nace de un requerimiento del ERS y de una norma (Ley 19.628, OWASP, ISO 27001). Estrategia basada en riesgo: se prueba primero lo que más daño causa.')
caja(s, 0.6, 1.4, 4.0, 2.55, 'Antes (EP3)', ['Plan ejecutado una vez', 'Sin regresión formal', 'Ejecución con apoyo manual', 'Resultado: 7 aprobados, 20 fallidos'], size=18)
caja(s, 4.75, 1.4, 4.0, 2.55, 'Ahora (ET)', ['Regresión de los 12 incidentes', 'Ejecución automatizada y repetible', 'Gate: sin críticos abiertos', f'Resultado: {cnt(N, "Aprobado")} aprobados, {cnt(N, "Fallido")} fallidos'], size=18)
caja(s, 8.9, 1.4, 3.9, 2.55, 'Por qué seguridad primero', ['Datos personales y bancarios', 'Casos P1: autenticación, roles, aislamiento y sesión', 'Normas: Ley 19.628, OWASP, ISO 27001'], size=18)
bullets(s, 0.6, 4.3, 12.2, 2.6, [
    'Estrategia basada en riesgo: P1 = riesgos que comprometen datos personales',
    'Combina SAST + SCA + secretos (código) con DAST + API + carga (sistema en ejecución)',
    'Criterio de salida automatizado: si un caso P1 falla, se bloquea la liberación',
    'Cada caso se vincula a un requerimiento del ERS y a una norma'], size=18)

# ------------------------------------------------------------------ 4 tipos de prueba
s = slide('3. Reajustes de las pruebas: tipos, origen e impacto', 'Pruebas', 'Integrante 2',
          '[3:15–5:00] Para cada tipo: de dónde sale (origen) y qué pasa si falla (impacto). Funcional: RF del ERS; impacto: el usuario no puede operar. Seguridad: NFR-SEG, RB y OWASP; impacto: fuga de datos '
          'personales y sanciones. Rendimiento: NFR-PERF; impacto: pérdida de usuarios; vimos p95 de 4 s frente a 300 ms. Usabilidad: NFR-USAB y Ley 20.422; impacto: se excluye a adultos mayores. '
          'Disponibilidad: NFR-DIS; impacto: pérdida de datos sin respaldo. Regresión: incidentes de EP3; impacto: reintroducir fallas ya corregidas. Distinguir hallazgo estático (hipótesis) de vulnerabilidad confirmada (prueba dinámica).')
filas = [('Tipo', 'Origen', 'Impacto si falla'),
         ('Funcional', 'RF-1.1 a 6.1, RB-1 y RB-3', 'El usuario no puede operar'),
         ('Seguridad (SAST/DAST)', 'NFR-SEG, RB-2/4, OWASP', 'Fuga de datos y sanciones legales'),
         ('Regresión', 'Incidentes INC-01 a 12', 'Reaparecen fallas corregidas'),
         ('Rendimiento', 'NFR-PERF-1 y 3', 'Lentitud y caídas (p95 4 s vs 300 ms)'),
         ('Usabilidad / accesibilidad', 'NFR-USAB, Ley 20.422', 'Se excluye a adultos mayores'),
         ('Disponibilidad / recuperación', 'NFR-DIS, NFR-SEG-7', 'Pérdida de datos sin respaldo')]
tb = s.shapes.add_table(len(filas), 3, Inches(0.6), Inches(1.45), Inches(12.1), Inches(4.4)).table
for c, w in enumerate((3.4, 4.1, 4.6)):
    tb.columns[c].width = Inches(w)
for r, f in enumerate(filas):
    for c, v in enumerate(f):
        cell = tb.cell(r, c)
        cell.text = v
        for p in cell.text_frame.paragraphs:
            for run in p.runs:
                run.font.size, run.font.name, run.font.bold = Pt(17), 'Arial', r == 0
                run.font.color.rgb = WHITE if r == 0 else DARK
        cell.fill.solid()
        cell.fill.fore_color.rgb = TEAL if r == 0 else (LIGHT if r % 2 else WHITE)
txt(s, 0.6, 6.15, 12.1, 0.8, 'Un hallazgo estático es una hipótesis; la prueba dinámica lo confirma o lo descarta.', 17, True, TEAL)

# ------------------------------------------------------------------ 5 herramientas
s = slide('Enfoques y herramientas de pruebas de seguridad', 'Pruebas', 'Integrante 2',
          '[5:00–6:00] Cada herramienta responde una pregunta distinta. Gitleaks: ¿hay secretos en el código? Semgrep y SonarQube (SAST): ¿hay patrones inseguros leyendo el código? Trivy (SCA): ¿las dependencias '
          'e imágenes tienen CVE? ZAP (DAST): ¿qué se ve mal desde afuera, cabeceras, CORS? Scripts de API: RBAC, IDOR, JWT, política de contraseñas. k6: carga. Son complementarias: SAST tiene falsos positivos, DAST solo ve lo expuesto. '
          'Resultado: Semgrep 2→0, Trivy 15→0, Gitleaks 0; ZAP encontró una alerta alta nueva sobre la versión de nginx.')
cols = [('Código (sin ejecutar)', ['Gitleaks: secretos', 'Semgrep / SonarQube: SAST', 'Trivy: dependencias e imágenes (SCA)']),
        ('Sistema en ejecución', ['OWASP ZAP: DAST (cabeceras, CORS)', 'Scripts de API: RBAC, IDOR, JWT', 'k6: carga y estrés']),
        ('Resultado de esta iteración', ['Semgrep 2 → 0', 'Trivy 15 → 0', 'Gitleaks 0', 'ZAP: 1 alerta alta nueva (nginx)'])]
for i, (t, l) in enumerate(cols):
    caja(s, 0.6 + i * 4.15, 1.5, 3.95, 3.6, t, l, size=19)
txt(s, 0.6, 5.5, 12.1, 1.2, 'Los enfoques se complementan: el SAST ve el código pero da falsos positivos; el DAST confirma si es explotable; el SCA cubre el código de terceros.', 18, True, TEAL)

# ------------------------------------------------------------------ 6 diagrama
s = slide('Controles de seguridad automatizados en el ciclo de desarrollo', 'Pruebas', 'Integrante 2',
          '[6:00–6:40] El pipeline ejecuta, en cada cambio, secretos, SAST, SCA, entorno efímero, pruebas de API, DAST, carga y finalmente el gate. Cada etapa verifica una norma. '
          'Si un caso P1 no pasa, se bloquea la publicación de las imágenes. Está definido en GitHub Actions (ci-cd.yml y devsecops.yml) y como script local que mide el tiempo de cada etapa.')
img = HERE.parent / 'Informe/img/diagrama_controles_automatizados.png'
s.shapes.add_picture(str(img), Inches(0.7), Inches(1.4), width=Inches(11.9))
txt(s, 0.7, 6.0, 12, 0.9, 'Mismo flujo en GitHub Actions y en el script local; cada etapa cita la norma que verifica.', 17, True, TEAL)

# ------------------------------------------------------------------ 7 ejecución y trazabilidad
s = slide('Ejecución de pruebas y trazabilidad con los requerimientos', 'Pruebas', 'Integrante 2',
          '[6:40–7:40] Recorrer una cadena completa con un caso: requerimiento RB-4 / NFR-SEG-4 (un editor solo lee) → caso PT-SEG-002 → se inicia sesión como editor y se intentan 7 escrituras → '
          'en EP3 el editor ejecutaba 6 de 7 y creaba un administrador; ahora 0 de 7 (todas 403) → evidencia en el archivo del caso → incidente INC-01 cerrado → norma: OWASP A01. '
          'Mostrar también un caso que sigue fallando (PT-SEG-003, TLS) para evidenciar que se informan los fallidos.')
pasos = [('Requerimiento', 'NFR-SEG-4 · RB-4\nEl editor solo lee'), ('Caso', 'PT-SEG-002\nRBAC en backend'), ('Ejecución', 'Editor intenta\n7 escrituras'),
         ('Evidencia', 'EP3: 6 de 7 exitosas\nET: 0 de 7 (403)'), ('Incidente / norma', 'INC-01 cerrado\nOWASP A01')]
for i, (t, b) in enumerate(pasos):
    caja(s, 0.5 + i * 2.5, 1.7, 2.3, 2.2, t, b.split('\n'), size=17)
    if i < 4:
        txt(s, 2.78 + i * 2.5, 2.4, 0.3, 0.6, '→', 26, True, TEAL)
bullets(s, 0.6, 4.4, 12.1, 2.5, [
    'Cada caso: requerimiento → entrada → resultado esperado → resultado obtenido → evidencia',
    'Se informan también los casos fallidos (p. ej. PT-SEG-003: sin TLS ni redirección HTTPS)',
    'Reinicio a datos semilla entre tandas; datos ficticios y solo entorno local (Ley 21.459)'], size=18)

# ------------------------------------------------------------------ 8 resultados
s = slide('Resultados de la ejecución: EP3 frente a ET', 'Incidentes', 'Integrante 3',
          f'[7:40–8:20] De 30 casos: EP3 {cnt(O, "Aprobado")} aprobados, {cnt(O, "Fallido")} fallidos y {cnt(O, "No ejecutado")} no ejecutados; ET {cnt(N, "Aprobado")}, {cnt(N, "Fallido")} y {cnt(N, "No ejecutado")}. '
          'Los 4 críticos (SEG-001, 002, 008 y 009) pasaron a Aprobado y el gate resulta APROBADO. Los 3 casos de interfaz se ejecutaron y siguen fallando. Aclarar que 3 casos no se ejecutaron porque requieren personas (USAB-002 y 003) u otros navegadores (COMP-002). '
          'No se esconde: no ejecutado no es aprobado.')
cd = CategoryChartData()
cd.categories = ['Aprobado', 'Fallido', 'No ejecutado']
cd.add_series('EP3', (cnt(O, 'Aprobado'), cnt(O, 'Fallido'), cnt(O, 'No ejecutado')))
cd.add_series('ET', (cnt(N, 'Aprobado'), cnt(N, 'Fallido'), cnt(N, 'No ejecutado')))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.4), Inches(7.2), Inches(5.4), cd)
ch = gf.chart
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
ch.category_axis.tick_labels.font.size = Pt(14)
ch.value_axis.tick_labels.font.size = Pt(12)
pl = ch.plots[0]
pl.has_data_labels = True
pl.data_labels.font.size = Pt(14)
pl.series[0].format.fill.solid()
pl.series[0].format.fill.fore_color.rgb = RGBColor(0x94, 0xA3, 0xB8)
pl.series[1].format.fill.solid()
pl.series[1].format.fill.fore_color.rgb = TEAL
caja(s, 8.2, 1.5, 4.6, 2.3, 'Gate de liberación', ['Antes: RECHAZADO (4 críticos)', 'Ahora: APROBADO', 'SEG-001, 002, 008 y 009 → Aprobado'], size=18)
caja(s, 8.2, 4.0, 4.6, 2.7, 'No ejecutados (3)', ['USAB-002 y 003: requieren personas', 'COMP-002: otros navegadores', 'No ejecutado ≠ aprobado'], size=18)

# ------------------------------------------------------------------ 9 incidentes
s = slide('4. Incidentes funcionales, no funcionales, normativos y legales', 'Incidentes', 'Integrante 3',
          '[8:20–9:10] Agrupar por tipo. Cerrados: los 4 críticos (INC-01 a 04) y las credenciales por defecto (INC-08). Abiertos funcionales: archivos sin validación y guardados en la BD (INC-06), sin paginación y borrado físico (INC-09), '
          'auditoría sin registrar descargas (INC-05 parcial). No funcional: retardo artificial de 4 s (INC-07). Normativos y legales: datos bancarios legibles en la BD y sin TLS (Ley 19.628 art. 11), sin política de privacidad (art. 4), accesibilidad insuficiente (Ley 20.422). '
          'Nuevo: ZAP reporta nginx con vulnerabilidades conocidas; se contrasta con el aviso del proveedor.')
caja(s, 0.5, 1.4, 3.0, 5.3, 'Funcionales', ['INC-06 archivos sin validar; binarios en la BD', 'INC-09 sin paginación; borrado físico', 'INC-05 descargas sin auditar (parcial)', 'Sin cierre de sesión en servidor'], size=17)
caja(s, 3.65, 1.4, 3.0, 5.3, 'No funcionales', ['INC-07 retardo artificial: p95 4,1 s vs 300 ms', 'INC-10 accesibilidad: Lighthouse 89; menú móvil de 239 px', 'Sin respaldo documentado (PT-DIS-001)'], size=17)
caja(s, 6.8, 1.4, 3.0, 5.3, 'Seguridad', ['Cerrados: INC-01 a 04 y INC-08', 'Abiertos: sin TLS, cabeceras, CORS abierto, X-Powered-By', 'Nuevo: nginx con CVE (ZAP)'], size=17)
caja(s, 9.95, 1.4, 2.9, 5.3, 'Normativos y legales', ['Datos bancarios legibles y sin TLS: Ley 19.628 art. 11', 'Sin política de privacidad: art. 4', 'Accesibilidad insuficiente: Ley 20.422'], size=17)

# ------------------------------------------------------------------ 10 mejoras + mantenimiento
s = slide('5. Propuestas de mejora y plan de mantenimiento', 'Mejoras', 'Integrante 3',
          '[9:10–9:50] Mejoras priorizadas: M1 TLS y HSTS; M2 cifrar datos bancarios en reposo; M3 cabeceras de seguridad y CORS restringido; M4 validar archivos y sacarlos de la BD; M5 quitar el retardo de 4 s. '
          'Plan de mantenimiento según ISO/IEC 14764: correctivo (críticos en 48 h con caso de regresión), preventivo (Dependabot semanal, escaneos en cada push, rotación de secretos), adaptativo (cambios normativos como la Ley 21.719) '
          'y perfectivo (rendimiento y accesibilidad), más respaldo diario con prueba de restauración mensual (ISO 27001 A.8.13). Se vigila con métricas: tiempo de remediación y vulnerabilidades abiertas.')
filas = [('#', 'Mejora', 'Norma'),
         ('M1', 'TLS 1.2+, redirección HTTPS y HSTS', 'Ley 19.628; OWASP A02'),
         ('M2', 'Cifrar datos bancarios en reposo', 'Ley 19.628; Ley 21.719'),
         ('M3', 'Cabeceras de seguridad y CORS restringido', 'OWASP A05'),
         ('M4', 'Validar archivos y sacarlos de la BD', 'RF-5.2, 5.3'),
         ('M5', 'Eliminar el retardo de 4 s', 'ISO/IEC 25010')]
tb = s.shapes.add_table(len(filas), 3, Inches(0.5), Inches(1.4), Inches(6.9), Inches(3.4)).table
for c, w in enumerate((0.7, 3.8, 2.4)):
    tb.columns[c].width = Inches(w)
for r, f in enumerate(filas):
    for c, v in enumerate(f):
        cell = tb.cell(r, c)
        cell.text = v
        for p in cell.text_frame.paragraphs:
            for run in p.runs:
                run.font.size, run.font.name, run.font.bold = Pt(13), 'Arial', r == 0
                run.font.color.rgb = WHITE if r == 0 else DARK
        cell.fill.solid()
        cell.fill.fore_color.rgb = TEAL if r == 0 else (LIGHT if r % 2 else WHITE)
caja(s, 7.7, 1.4, 5.1, 5.4, 'Plan de mantenimiento (ISO/IEC 14764)', [
    'Correctivo: críticos en 48 h, con caso de regresión',
    'Preventivo: Dependabot semanal; Gitleaks, Semgrep y Trivy en cada push; rotación de secretos',
    'Adaptativo: cambios normativos (Ley 21.719), versiones de Node y navegadores',
    'Perfectivo: rendimiento y accesibilidad con k6 y axe',
    'Continuidad: respaldo diario y restauración probada cada mes (ISO 27001 A.8.13)'], size=14)
txt(s, 0.5, 5.1, 6.9, 1.7, 'Métricas: tiempo de remediación, vulnerabilidades abiertas por severidad, % de casos aprobados y resultado de la prueba de restauración.', 15, True, TEAL)

# ------------------------------------------------------------------ 11 conclusión
s = slide('6. Conclusión: calidad, seguridad y cumplimiento normativo', 'Conclusión', 'Integrante 3',
          '[9:50–10:00] Mensaje final: los 4 riesgos críticos están cerrados y verificados con regresión; el sistema aún no está listo para datos reales sin resolver TLS, cifrado en reposo y cabeceras. '
          'Recomendación: liberación condicionada. La automatización permite repetir la verificación en cada cambio. Cerrar invitando a preguntas.')
caja(s, 0.6, 1.5, 4.0, 3.6, 'Calidad', ['Casos aprobados: 7 → 11 de 30', 'Rendimiento aún incumple (4 s vs 300 ms)', 'Soporta 200 usuarios sin fallos'], size=19)
caja(s, 4.75, 1.5, 4.0, 3.6, 'Seguridad', ['4 críticos cerrados y verificados', 'Gitleaks, Semgrep y Trivy sin hallazgos', 'Pendiente: TLS, cifrado, cabeceras'], size=19)
caja(s, 8.9, 1.5, 3.9, 3.6, 'Cumplimiento normativo', ['Deber de cuidado: credenciales y acceso, cumplido', 'Pendiente: datos bancarios, TLS, privacidad', 'Accesibilidad insuficiente (Ley 20.422)'], size=19)
txt(s, 0.6, 5.5, 12.2, 1.4, 'Recomendación: liberación condicionada. Resolver M1 a M4 antes de operar con datos reales; las pruebas automatizadas repiten esta verificación en cada cambio.', 20, True, TEAL)

# ------------------------------------------------------------------ 12 cierre
N_SLIDES += 1
s = prs.slides.add_slide(BLANK)
fondo = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
fondo.fill.solid()
fondo.fill.fore_color.rgb = TEAL
fondo.line.fill.background()
txt(s, 0.9, 2.8, 11.5, 1.2, 'Gracias. ¿Preguntas?', 44, True, WHITE, PP_ALIGN.CENTER)
s.notes_slide.notes_text_frame.text = 'Ronda de 5 minutos de preguntas: responde quien recibe la pregunta; los tres deben dominar todo el flujo.'

out = HERE / 'ET_Presentacion_Atlas.pptx'
prs.save(out)
print('Generado:', out, '·', N_SLIDES, 'diapositivas')
