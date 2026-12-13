#!/usr/bin/env python3
"""Genera el informe del ET (PDF) con el formato de la pauta: títulos Arial 14, cuerpo Arial 11,
interlineado 1,5, márgenes normales, portada con integrantes, carrera, sección, docente y fecha.

Las tablas de resultados se leen de ../Evidencias/resultados_ejecucion.json (generado por consolidar.py),
así que el informe siempre refleja la última ejecución.

Uso:   python generar_informe.py            -> ET_003V_GRUPO_X_BORRADOR.pdf
       ET_FINAL=1 python generar_informe.py -> ET_003V_GRUPO_X.pdf (sin marcas de borrador)
Requiere: Google Chrome (impresión a PDF) y matplotlib (diagrama).
"""
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ET = HERE.parent
REPO = ET.parent
IMG = HERE / 'img'
IMG.mkdir(exist_ok=True)
FINAL = os.environ.get('ET_FINAL') == '1'
CHROME = os.environ.get('CHROME_EXE', r'C:\Program Files\Google\Chrome\Application\chrome.exe')

N = json.loads((ET / 'Evidencias/resultados_ejecucion.json').read_text(encoding='utf-8'))
O = json.loads((REPO / '02-EP3_Informe/Evidencias/ejecucion/resultados_ejecucion.json').read_text(encoding='utf-8'))
CASOS = sorted(k for k in N if k.startswith('PT-'))
_nuevos = ET / 'Evidencias/resultados_nuevos.json'
NUEVOS = json.loads(_nuevos.read_text(encoding='utf-8')) if _nuevos.exists() else {}
_ers2 = ET / 'Evidencias/resultados_ers2.json'
ERS2 = json.loads(_ers2.read_text(encoding='utf-8')) if _ers2.exists() else {}
AUTH_JS = (REPO / 'CodigoFuenteA/BACKEND/src/middleware/auth.js').read_text(encoding='utf-8')
GATE_PY = (REPO / 'automatizacion/gate.py').read_text(encoding='utf-8')


def extracto(texto, ini, fin):
    """Fragmento de un archivo entre dos marcadores (ambos incluidos)."""
    i = texto.index(ini)
    j = texto.index(fin, i) + len(fin)
    return texto[i:j].replace('\r\n', '\n')


def codigo(txt):
    return '<pre>' + esc(txt) + '</pre>'



def esc(s):
    return html.escape(str(s), quote=False)


def cuenta(d, v):
    return sum(1 for k in d if k.startswith('PT-') and d[k].get('veredicto') == v)


def pend(txt):
    """Marca de pendiente: solo aparece en el borrador."""
    return '' if FINAL else f'<div class="pend"><b>PENDIENTE:</b> {esc(txt)}</div>'


def tabla(cab, filas, cls=''):
    h = ''.join(f'<th>{esc(c)}</th>' for c in cab)
    b = ''.join('<tr>' + ''.join(f'<td>{c if str(c).startswith("<") else esc(c)}</td>' for c in f) + '</tr>' for f in filas)
    return f'<table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'


def figura(archivo, pie, ancho='100%'):
    return f'<figure><img src="img/{archivo}" style="width:{ancho}"><figcaption>{esc(pie)}</figcaption></figure>'


def ver(v):
    c = {'Aprobado': 'ok', 'Fallido': 'no'}.get(v, 'na')
    return f'<span class="{c}">{esc(v)}</span>'


def resumen_crit(c):
    return f"{sum(1 for x in c if x['cumple'])}/{len([x for x in c if x['cumple'] is not None])}"


# ---------------------------------------------------------------- figuras
def diagrama_pipeline():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    etapas = [
        ('Commit / PR', 'Git + revisión', 'ISO 27001 A.8.32'),
        ('Compilación', 'npm ci · lint · build', 'ISO 25010'),
        ('Secretos', 'Gitleaks', 'Ley 19.628 art. 11'),
        ('SAST', 'Semgrep', 'OWASP Top 10'),
        ('SCA / imágenes', 'Trivy · Dependabot', 'OWASP A06'),
        ('Entorno efímero', 'Docker Compose', 'Datos ficticios'),
        ('Pruebas API', 'ejecutar_api.py', 'OWASP A01/A02/A07'),
        ('DAST', 'OWASP ZAP', 'OWASP A05'),
        ('Carga', 'k6', 'ISO 25010 eficiencia'),
        ('Gate', 'gate.py', 'Sin críticos abiertos'),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.4)
    ax.axis('off')
    col = {'Gate': '#0f766e'}
    for i, (t, h, n) in enumerate(etapas):
        fila, pos = divmod(i, 5)
        x = 0.15 + pos * 1.98
        y = 2.55 - fila * 2.05
        ax.add_patch(FancyBboxPatch((x, y), 1.7, 1.25, boxstyle='round,pad=0.03', fc=col.get(t, '#e6f4f1'), ec='#0f766e', lw=1.4))
        tc = 'white' if t == 'Gate' else '#0b3d38'
        ax.text(x + 0.85, y + 0.93, f'{i + 1}. {t}', ha='center', va='center', fontsize=9.5, fontweight='bold', color=tc)
        ax.text(x + 0.85, y + 0.55, h, ha='center', va='center', fontsize=8.5, color=tc)
        ax.text(x + 0.85, y + 0.2, n, ha='center', va='center', fontsize=7.3, style='italic', color=tc)
        if pos < 4:
            ax.annotate('', xy=(x + 1.95, y + 0.62), xytext=(x + 1.72, y + 0.62), arrowprops=dict(arrowstyle='->', color='#0f766e', lw=1.6))
    ax.annotate('', xy=(0.15 + 0.85, 2.55 - 2.05 + 1.28), xytext=(0.15 + 4 * 1.98 + 0.85, 2.55 - 0.02), arrowprops=dict(arrowstyle='->', color='#0f766e', lw=1.6, connectionstyle='angle,angleA=0,angleB=90,rad=0'))
    ax.text(5, 0.12, 'Si el gate encuentra un caso crítico (P1) sin aprobar, el job falla (código 1) y el cambio queda rechazado; encadenar la publicación a este gate es la mejora M12.', ha='center', fontsize=9, color='#7f1d1d')
    fig.savefig(IMG / 'diagrama_controles_automatizados.png', dpi=200, bbox_inches='tight')
    plt.close(fig)


def captura_log(caso_slug, nombre, max_lineas=26):
    f = next(ET.glob(f'Evidencias/{caso_slug}_01_*.txt'))
    lineas = f.read_text(encoding='utf-8', errors='replace').splitlines()[:max_lineas]
    cuerpo = '\n'.join(l[:118] for l in lineas)
    page = ('<html><meta charset="utf-8"><body style="margin:0;background:#0f172a"><pre style="margin:0;padding:14px;color:#e2e8f0;'
            "font:12px/1.35 Consolas,'Courier New',monospace;white-space:pre-wrap\">" + esc(cuerpo) + '</pre></body></html>')
    tmp = Path(tempfile.gettempdir()) / f'{caso_slug}.html'
    tmp.write_text(page, encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1000,640',
                    f'--screenshot={IMG / nombre}', tmp.as_uri()], capture_output=True)


# ---------------------------------------------------------------- contenido
def cortes(doc):
    """Permite partir solo las cadenas muy largas (hashes, rutas), sin cortar palabras normales."""
    partes = re.split(r'(<style>.*?</style>|<pre.*?</pre>|<[^>]+>|&#?\w+;)', doc, flags=re.S)
    for i in range(0, len(partes), 2):
        partes[i] = re.sub(r'\S{24,}', lambda m: '<wbr>'.join(m.group(0)[j:j + 16] for j in range(0, len(m.group(0)), 16)), partes[i])
    return ''.join(partes)


CSS = """
@page { size: A4; margin: 2.54cm; @bottom-center { content: counter(page); font: 10pt Arial; } }
body { margin: 0; font: 11pt/1.5 Arial, Helvetica, sans-serif; text-align: justify; color: #000; }
h1, h2, h3 { font-family: Arial, Helvetica, sans-serif; font-size: 14pt; font-weight: bold; line-height: 1.3; margin: 18pt 0 8pt; page-break-after: avoid; text-align: left; }
h3 { font-weight: normal; font-style: italic; }
p { margin: 0 0 8pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 12pt; font-size: 10pt; line-height: 1.25; text-align: left; page-break-inside: auto; }
th, td { border: 0.6pt solid #555; padding: 3pt 4pt; vertical-align: top; overflow-wrap: break-word; }
th { background: #dbeee9; }
tr { page-break-inside: avoid; }
figure { margin: 8pt 0 12pt; text-align: center; page-break-inside: avoid; }
figcaption { font-size: 9.5pt; font-style: italic; text-align: center; }
.ok { color: #166534; font-weight: bold; } .no { color: #991b1b; font-weight: bold; } .na { color: #555; }
.pend { border: 1pt dashed #b45309; background: #fffbeb; padding: 5pt 8pt; margin: 8pt 0; font-size: 10pt; line-height: 1.35; }
.portada { text-align: center; page-break-after: always; padding-top: 3.2cm; }
.portada h1 { text-align: center; font-size: 14pt; margin: 6pt 0; }
.portada table { width: 78%; margin: 22pt auto; font-size: 11pt; }
.portada td { border: none; border-bottom: 0.6pt solid #999; padding: 6pt; }
.salto { page-break-before: always; }
ul, ol { margin: 0 0 8pt; padding-left: 20pt; }
pre { font: 8.5pt/1.3 Consolas, 'Courier New', monospace; background: #f4f4f4; border: 0.6pt solid #bbb; padding: 5pt 7pt; text-align: left; white-space: pre-wrap; page-break-inside: avoid; }
code { font: 9.5pt Consolas, 'Courier New', monospace; overflow-wrap: break-word; }
"""


def portada():
    borrador = ''
    return f"""
<div class="portada">
<p>Duoc UC</p>
<h1>ISY1102 — Seguridad y Calidad en el Desarrollo de Software</h1>
<h1>Evaluación Final Transversal (ET) — Encargo</h1>
<h1>Iteración de control de calidad, seguridad y cumplimiento normativo del sistema Atlas</h1>
<table>
<tr><td><b>Integrantes</b></td><td>Victor Silva<br>Jonathan Guerra<br>Darlette Morales</td></tr>
<tr><td><b>Carrera</b></td><td>Ingeniería en Informática</td></tr>
<tr><td><b>Sección</b></td><td>003V</td></tr>
<tr><td><b>Docente</b></td><td>Cristian Eduardo Medina Cespedes</td></tr>
<tr><td><b>Fecha</b></td><td>17 de diciembre de 2026</td></tr>
</table>{borrador}
</div>"""


def indice():
    sec = ['Introducción y contexto del sistema', 'Clasificación de requerimientos', 'Ajustes del plan de pruebas',
           'Diseño de casos de pruebas', 'Ejecución de pruebas', 'Resultados, evidencias y capturas de pruebas efectuadas',
           'Propuesta de mejora', 'Conclusiones sobre calidad, seguridad y cumplimiento normativo', 'Anexos']
    return '<h1>Índice</h1><ol>' + ''.join(f'<li>{s}</li>' for s in sec) + '</ol>'


def s1():
    return f"""
<h1 class="salto">1. Introducción y contexto del sistema</h1>
<h2>1.1 Empresa, sistema y objetivos</h2>
<p>CreaLab es una empresa de soluciones tecnológicas para pymes que desarrolla <b>Atlas</b>, una plataforma web de gestión de clientes y contratos para implementar en Chile. El sistema almacena información sensible de los clientes de cada pyme (nombre, RUT, dirección, contratos y datos financieros), por lo que debe cumplir de forma estricta con la normativa de protección de datos personales y con estándares de seguridad y calidad de software.</p>
<p>Objetivo del sistema: centralizar la gestión de clientes y contratos de cada empresa, con acceso diferenciado por rol, trazabilidad de las acciones críticas y disponibilidad desde computadores, tablets y móviles, con un desempeño adecuado y accesibilidad para adultos mayores. Objetivo de este informe: realizar una <b>nueva iteración del control de calidad y seguridad</b> sobre la versión modificada de Atlas (nuevas funcionalidades y corrección de las vulnerabilidades detectadas en la versión anterior) y evidenciar su estado de cumplimiento.</p>
<h2>1.2 Módulos y arquitectura</h2>
{tabla(['Módulo', 'Función'], [
    ['Autenticación', 'Registro, inicio de sesión con JWT, roles administrador y editor.'],
    ['Gestión de clientes', 'Creación, edición, eliminación, búsqueda y listado de clientes por empresa.'],
    ['Contratos', 'Contratos asociados a un cliente, con documento adjunto (PDF y otros) y estado por fechas.'],
    ['Auditoría', 'Registro de acciones de los usuarios y alertas de seguridad.']])}
<p>Arquitectura: aplicación de tres capas desplegada con Docker Compose. El <b>frontend</b> (React con Vite) se sirve mediante nginx; el <b>backend</b> es una API REST en Node.js y Express con documentación OpenAPI en <code>/docs</code> y autenticación mediante JWT; la <b>base de datos</b> es PostgreSQL 15. Los tres contenedores se comunican por una red interna (<code>atlas-network</code>) y exponen frontend, API y base de datos en puertos configurables por variables de entorno.</p>
{figura('cap_frontend_login.png', 'Figura 1. Pantalla de inicio de sesión de Atlas en el entorno de pruebas (localhost, datos ficticios).', '62%')}
<h2>1.3 Rol de la calidad y del cumplimiento legal y normativo</h2>
<p>La calidad del software no es una etapa final sino una propiedad que se construye y se verifica durante todo el ciclo de vida. En Atlas contribuye directamente al éxito del proyecto: un defecto de seguridad no solo es un error técnico, sino que expone a los clientes de las pymes y a la propia empresa a consecuencias legales y reputacionales. Para estructurar el criterio de calidad se usa <b>ISO/IEC 25010</b> (seguridad, fiabilidad, eficiencia, usabilidad, compatibilidad, mantenibilidad).</p>
<p>El cumplimiento legal y normativo es parte del proceso de desarrollo y no un trámite posterior. Marco aplicable a Atlas:</p>
{tabla(['Norma', 'Disposición relevante', 'Ejemplo en Atlas'], [
    ['Ley 19.628 (vida privada y datos personales)', 'Art. 11: deber de cuidado de los datos; art. 4: consentimiento.', 'Contraseñas almacenadas en texto plano en la versión anterior vulneraban el deber de cuidado; hoy se verifican con bcrypt (PT-SEG-001).'],
    ['Ley 21.719 (nueva ley de protección de datos)', 'Principios de licitud, proporcionalidad y seguridad; Agencia de Protección de Datos Personales.', 'Orienta la minimización y el cifrado de datos bancarios (PT-SEG-004). Publicada el 13-dic-2024; su entrada en vigor se postergó al 15 de octubre de 2027 (Ley 21.855, D.O. 23-nov-2026). Hoy rige la Ley 19.628.'],
    ['Ley 21.459 (delitos informáticos)', 'Sanciona el acceso ilícito a sistemas.', 'Límite ético de las pruebas: solo el entorno Docker local entregado, con datos ficticios.'],
    ['Ley 20.422 (inclusión)', 'Accesibilidad universal.', 'Requisito de adultos mayores (NFR-USAB-1), evaluado con WCAG 2.1 AA.'],
    ['OWASP Top 10 2021 / ASVS', 'Catálogo de riesgos y controles de seguridad.', 'Clasificación de cada incidente (A01 control de acceso, A02 criptografía, A05 configuración, A07 autenticación).'],
    ['ISO/IEC 27001:2022 Anexo A', 'A.8.8 vulnerabilidades técnicas; A.8.13 respaldo; A.8.15 registros; A.8.28 codificación segura.', 'Fundamento de los controles automatizados y del plan de mantenimiento (secciones 5 y 7).']])}
<h3>El cumplimiento en cada fase del ciclo de vida</h3>
<p>El cumplimiento no se verifica una sola vez al final: cada fase del desarrollo tiene una actividad normativa concreta, y en Atlas cada una tiene un ejemplo verificable.</p>
{tabla(['Fase', 'Actividad de cumplimiento legal y normativo', 'Ejemplo en Atlas'], [
    ['Requisitos', 'Convertir las obligaciones legales en requerimientos verificables.', 'NFR-SEG-2 (hash de contraseñas) nace del art. 11 de la Ley 19.628; NFR-USAB-1 de la Ley 20.422.'],
    ['Diseño', 'Privacidad y seguridad desde el diseño; minimización de datos.', 'El número de cuenta bancaria debería cifrarse o no almacenarse completo (mejora M2).'],
    ['Implementación', 'Codificación segura y revisión de código.', 'bcrypt, middleware de roles y secreto JWT obligatorio (ISO 27001 A.8.28).'],
    ['Pruebas', 'Casos con origen normativo y criterio de salida.', 'PT-SEG-001 a 009 y gate que rechaza el cambio si falla un caso P1.'],
    ['Despliegue y operación', 'Configuración segura, registros y respaldo.', 'Contenedores sin root (PT-NEW-003), auditoría (A.8.15) y respaldo (A.8.13).'],
    ['Mantenimiento', 'Gestión de vulnerabilidades y de cambios normativos.', 'Dependabot, escaneos en cada cambio y revisión semestral del marco legal (sección 7.2).']])}
<h3>Importancia de la calidad, la seguridad y el cumplimiento legal</h3>
<p>Los tres aspectos están encadenados. Un defecto de calidad, como no validar el rol en el backend, es a la vez una vulnerabilidad (escalada de privilegios, OWASP A01) y un posible incumplimiento legal del deber de cuidado de los datos personales (Ley 19.628 art. 11), con consecuencias para CreaLab: sanciones, pérdida de confianza de las pymes clientes y costo de remediación. La iteración anterior lo mostró con cuatro defectos críticos de Atlas; corregirlos antes de operar con datos reales costó una iteración de desarrollo y pruebas, mientras que en producción habrían podido significar exposición de datos de terceros. Por eso los tres aspectos se evalúan con las mismas pruebas y el mismo criterio de salida.</p>
<h2>1.4 Qué cambió respecto de la versión anterior</h2>
<p>En la iteración anterior (EP3) se ejecutó el plan sobre la versión original: 7 casos aprobados, 20 fallidos y 12 incidentes, 4 de ellos críticos (contraseñas sin hash, ausencia de control de rol en el backend, falta de aislamiento entre empresas y secreto JWT por defecto). La versión actual corrige esos incidentes e incorpora controles de calidad automatizados (CI/CD y escaneos de seguridad en cada cambio).</p>
<h2>1.5 Cambios del ERS v2.0 (24 de junio de 2026)</h2>
<p>El ERS vigente para esta iteración es la versión 2.0 de CreaLab SpA, que según su historial «modifica el alcance y adapta los requerimientos a nuevas decisiones del área de negocios». Respecto de la versión 1.1 en que se basó EP3, cambian cinco aspectos:</p>
{tabla(['#', 'Cambio', 'Requerimiento', 'Efecto en las pruebas'], [
    ['1', 'Nuevo: bloqueo temporal tras N intentos fallidos de inicio de sesión (criterio: 5 intentos, 15 minutos).', 'RF-1.3', 'Caso nuevo PT-FUNC-012'],
    ['2', 'Se permiten múltiples documentos por contrato (antes uno).', 'RF-5.2', 'Caso nuevo PT-FUNC-013 y ajuste de PT-FUNC-001'],
    ['3', 'Se elimina el requerimiento del enlace para compartir el documento; el alcance menciona compartir el acceso mediante invitación.', 'ex RF-5.5', 'PT-FUNC-009 deja de medir el enlace'],
    ['4', 'Validaciones directas en los campos, con errores visibles que eviten equivocaciones (antes: flujo clientes → contratos).', 'NFR-USAB-4', 'Caso nuevo PT-USAB-004'],
    ['5', 'Se quita «backups» de la lista de seguridad del alcance; el respaldo sigue exigido por NFR-SEG-7.', 'NFR-SEG-7', 'Sin cambio en PT-DIS-001']])}
<p><b>Arquitectura actualizada.</b> El ERS v2.0 fija las tecnologías de la solución. Cliente: React 19.1.1, Material UI 7.3.4, Tailwind 3.4.14 y axios 1.13.1. Servidor: Express 4.19.2, pg 8.12.0, jsonwebtoken 9.0.2 y CORS 2.8.5, sobre PostgreSQL. Restricciones relevantes para las pruebas: política de contraseñas por defecto de 12 caracteres con mayúscula, minúscula, número y símbolo; hash con bcrypt; TLS en todas las comunicaciones; documentos en almacenamiento interno referenciado en la base de datos; accesibilidad con fuente mínima de 12 px, contraste suficiente, etiquetas ARIA, navegación por teclado y objetivos táctiles mínimos.</p>
"""


def s2():
    return f"""
<h1>2. Clasificación de requerimientos</h1>
<p>Los requerimientos del ERS se clasifican en funcionales, no funcionales, de seguridad y normativos. Un mismo requerimiento puede tener además un fundamento legal; por eso la clasificación normativa se presenta como una vista transversal.</p>
{tabla(['Clase', 'Requerimientos', 'Cantidad', 'Casos de prueba'], [
    ['Funcionales (RF)', 'RF-1.1 a RF-6.1: autenticación y bloqueo de intentos, empresas, usuarios y roles, clientes, contratos con múltiples documentos, auditoría', '17', 'PT-FUNC-001 a 013'],
    ['No funcionales: rendimiento', 'NFR-PERF-1 (CRUD < 300 ms), NFR-PERF-2 (página < 2 s), NFR-PERF-3 (200 usuarios)', '3', 'PT-PERF-001 a 004'],
    ['No funcionales: usabilidad', 'NFR-USAB-1 a 4 (legibilidad, flujos claros, ayuda contextual, validaciones directas en los campos)', '4', 'PT-USAB-001 a 004'],
    ['No funcionales: disponibilidad y mantenimiento', 'NFR-DIS-1 (99,5 % mensual), NFR-DIS-2 (ventana de mantenimiento y migración segura)', '2', 'PT-DIS-001'],
    ['No funcionales: compatibilidad', 'NFR-COMPAT-1 (últimas 2 versiones de navegadores), NFR-COMPAT-2 (responsivo)', '2', 'PT-COMP-001, 002'],
    ['De seguridad', 'NFR-SEG-1 a 9: TLS, hashing, cifrado en reposo, RBAC, CSRF/XSS/SQLi, logs, respaldo, datos personales, JWT', '9', 'PT-SEG-001 a 009, PT-DIS-001'],
    ['Reglas de negocio', 'RB-1 a RB-5: unicidad de correo, aislamiento por empresa, contrato con un cliente, permisos de editor y administrador', '5', 'PT-FUNC-001, 004; PT-SEG-002, 009']])}
<p>Total del ERS de referencia: <b>42 requerimientos</b> (17 funcionales, 20 no funcionales y 5 reglas de negocio) más 2 criterios de aceptación de interfaz. Con el ERS v2.0 se suma RF-1.3 y se retira RF-5.5, por lo que el total se mantiene. Los 30 casos del plan base y los casos nuevos PT-FUNC-012, PT-FUNC-013 y PT-USAB-004 cubren el 100 % de ellos (matriz de trazabilidad, Anexo A).</p>
<h2>2.1 Requerimientos con fundamento normativo</h2>
{tabla(['Requerimiento', 'Fundamento legal o normativo', 'Riesgo si se incumple'], [
    ['NFR-SEG-2 hashing de contraseñas', 'Ley 19.628 art. 11; OWASP A02/A07', 'Un acceso a la base de datos expone credenciales reutilizables.'],
    ['NFR-SEG-3 cifrado de datos sensibles en reposo', 'Ley 19.628 art. 11; Ley 21.719 (seguridad y minimización)', 'Los datos bancarios de los clientes quedan legibles.'],
    ['NFR-SEG-1 TLS', 'Ley 19.628 art. 11; OWASP A02', 'Intercepción de credenciales y datos en tránsito.'],
    ['RF-1.3 bloqueo tras intentos fallidos', 'OWASP A07 (fallos de identificación y autenticación); ISO 27001 A.8.5', 'Un atacante puede adivinar contraseñas por fuerza bruta sin freno.'],
    ['NFR-SEG-4 y RB-2, RB-4 control de acceso y aislamiento', 'Confidencialidad entre empresas; OWASP A01', 'Una empresa podría ver o alterar los datos de otra.'],
    ['NFR-SEG-6 y RF-6.1 logs y auditoría', 'ISO 27001 A.8.15; OWASP A09', 'Sin trazabilidad ni detección de abusos.'],
    ['NFR-USAB-1 accesibilidad', 'Ley 20.422; WCAG 2.1 AA', 'Exclusión de adultos mayores y usuarios con discapacidad.'],
    ['NFR-SEG-7 y NFR-DIS-1 respaldo y disponibilidad', 'ISO 27001 A.8.13; ISO 25010 fiabilidad', 'Pérdida de datos de clientes sin posibilidad de recuperación.']])}

"""


def s3():
    return f"""
<h1>3. Ajustes del plan de pruebas</h1>
<h2>3.1 Introducción, alcance, objetivos y estrategia</h2>
<p><b>Introducción.</b> Este plan ajusta el plan de pruebas de EP1 y EP3 a la versión modificada de Atlas. Su propósito es que cada requerimiento del ERS y cada norma aplicable tenga al menos una prueba que lo verifique, que cada incidente corregido tenga una prueba de regresión y que la ejecución sea repetible y automatizada. Documentos base: ERS de Atlas v2.0, matriz de trazabilidad (Anexo A) y pauta del ET.</p>
<p><b>Vinculación con requerimientos y normas.</b> Los 30 casos del plan base y los 3 casos nuevos del ERS v2.0 se asocian a los 42 requerimientos con una cobertura de diseño del 100 % (17 de 17 funcionales, 9 de 9 de seguridad, 3 de 3 de rendimiento, 4 de 4 de usabilidad, 2 de 2 de disponibilidad, 2 de 2 de compatibilidad y 5 de 5 reglas de negocio), y cada caso cita la norma que lo origina (secciones 2 y 3.2).</p>
<p><b>Alcance.</b> Los 30 casos del plan base más los casos nuevos de esta iteración (3 de verificación de correcciones y 3 de los cambios del ERS v2.0) sobre los 42 requerimientos del ERS v2.0, en el entorno Docker local con datos ficticios. <b>Objetivos:</b> (1) verificar que los incidentes críticos y graves de la iteración anterior quedaron corregidos (regresión); (2) detectar nuevas vulnerabilidades introducidas por los cambios; (3) comprobar la conformidad con los requerimientos y la normativa; (4) automatizar la ejecución para que sea repetible en cada cambio.</p>
<p><b>Estrategia.</b> Basada en riesgo: los casos que cubren riesgos que comprometen datos personales (autenticación, autorización, aislamiento entre empresas, sesión) tienen prioridad P1 y bloquean la liberación si no se aprueban. Se combina análisis estático (SAST) y de dependencias (SCA) sobre el código, análisis dinámico (DAST) y pruebas de API sobre el sistema en ejecución, y pruebas de carga. Se agrega, respecto de la iteración anterior, la <b>prueba de regresión</b> de cada incidente corregido y un <b>criterio de salida automatizado</b> (gate).</p>
<h2>3.2 Tipos de prueba y su propósito</h2>
<p>Las pruebas se clasifican según cuatro criterios. <b>Por objetivo:</b> las <i>funcionales</i> verifican qué hace el sistema (flujos, validaciones, reglas de negocio) y las <i>no funcionales</i> verifican cómo lo hace (seguridad, rendimiento, usabilidad, compatibilidad, disponibilidad); ambas importan porque un sistema que cumple sus funciones pero filtra datos o es inaccesible incumple su finalidad y la norma. <b>Por técnica:</b> caja negra (API y pantallas sin mirar el código), caja blanca (SAST sobre el código) y caja gris (scripts que conocen el modelo de roles y empresas). <b>Por ejecución:</b> estáticas (sin ejecutar el sistema: Semgrep, SonarQube, Trivy, Gitleaks) y dinámicas (con el sistema en marcha: ZAP, k6, scripts). <b>Por nivel:</b> el repositorio de Atlas no incluye pruebas unitarias ni de integración (su <code>package.json</code> solo define <code>start</code> y <code>dev</code>), por lo que las pruebas de este plan son de sistema y de aceptación sobre el sistema desplegado; incorporar pruebas unitarias es la mejora M11.</p>
{tabla(['Tipo', 'Propósito', 'Origen (requerimiento / norma)', 'Casos', 'Herramienta'], [
    ['Funcional', 'Verificar que cada función cumple lo especificado (flujos, validaciones, reglas de negocio).', 'RF-1.1 a 6.1; RB-1, 3', 'PT-FUNC-001 a 013', 'Script de API (Python), OpenAPI'],
    ['Regresión', 'Comprobar que los incidentes corregidos no reaparecen y que lo corregido no rompe lo existente.', 'Incidentes INC-01 a 12', 'Casos P1 en cada ciclo', 'Gate automatizado'],
    ['Seguridad (caja negra / DAST)', 'Atacar el sistema en ejecución: inyección, XSS, cabeceras, CORS, fuerza bruta, IDOR.', 'NFR-SEG-4, 5, 9; RB-2; OWASP Top 10', 'PT-SEG-002, 005, 008, 009', 'OWASP ZAP, scripts de API'],
    ['Seguridad (caja blanca / SAST y SCA)', 'Detectar defectos y dependencias vulnerables leyendo el código y los manifiestos.', 'NFR-SEG-2, 8; OWASP A06; ISO 27001 A.8.28', 'PT-SEG-001, 007', 'Semgrep, SonarQube, Trivy, Gitleaks'],
    ['Normativa', 'Evidenciar el cumplimiento técnico de protección de datos personales.', 'Ley 19.628; Ley 21.719', 'PT-SEG-004, 007', 'Revisión de BD y código'],
    ['Rendimiento (carga y estrés)', 'Medir tiempos de respuesta y comportamiento con 20 y 200 usuarios concurrentes.', 'NFR-PERF-1, 3', 'PT-PERF-001 a 004', 'k6'],
    ['Usabilidad y accesibilidad', 'Verificar legibilidad, contraste y flujos para adultos mayores.', 'NFR-USAB-1 a 4; Ley 20.422; WCAG 2.1 AA', 'PT-USAB-001 a 004', 'axe-core, Lighthouse'],
    ['Compatibilidad', 'Verificar el funcionamiento en distintos dispositivos y navegadores.', 'NFR-COMPAT-1, 2', 'PT-COMP-001, 002', 'Chrome (emulación de viewport)'],
    ['Disponibilidad y recuperación', 'Verificar reinicio automático, respaldo y restauración de datos.', 'NFR-DIS-1, 2; NFR-SEG-7; ISO 27001 A.8.13', 'PT-DIS-001', 'Docker, pg_dump']])}
<h2>3.3 Herramientas de seguridad y su función</h2>
{tabla(['Herramienta', 'Enfoque', 'Qué detecta', 'Ejemplo en Atlas', 'Norma'], [
    ['Gitleaks', 'Detección de secretos', 'Credenciales y claves versionadas en el código.', 'Esta iteración: 0 hallazgos sobre una copia limpia del código.', 'Ley 19.628 art. 11; OWASP A05'],
    ['Semgrep', 'SAST (reglas OWASP Top 10, Node.js, JWT)', 'Patrones inseguros: SQL por concatenación, JWT mal configurado, XSS.', 'Iteración anterior: 2 hallazgos; ahora 0.', 'OWASP Top 10; ISO 27001 A.8.28'],
    ['SonarQube Community', 'SAST y calidad de código', 'Vulnerabilidades, bugs de confiabilidad y code smells.', 'Iteración anterior: credencial de BD por defecto (Blocker) y 25 bugs de promesas sin manejo de errores.', 'ISO/IEC 25010'],
    ['Trivy', 'SCA e imágenes/IaC', 'Dependencias y configuraciones con CVE de severidad alta o crítica.', 'Iteración anterior: 15 hallazgos (p. ej. multer 1.x); ahora 0.', 'OWASP A06; ISO 27001 A.8.8'],
    ['OWASP ZAP baseline', 'DAST pasivo', 'Cabeceras ausentes, CORS, divulgación de versiones, cookies.', 'Sin CSP, CORS abierto y nginx con versión vulnerable (alerta alta).', 'OWASP A05'],
    ['k6', 'Carga y estrés', 'Latencia p95, tasa de errores y estabilidad bajo carga.', 'GET /clientes p95 de 4,14 s frente a 300 ms; 200 usuarios sin fallos.', 'ISO 25010 eficiencia'],
    ['Scripts de API (Python)', 'Pruebas funcionales y de seguridad automatizadas', 'RBAC, aislamiento entre empresas, política de contraseñas, JWT, validaciones.', 'El editor ejecutaba 6 de 7 escrituras; ahora 0 de 7.', 'OWASP A01/A02/A07']])}
<p>Los enfoques son complementarios: el SAST encuentra defectos sin ejecutar el sistema pero produce falsos positivos; el DAST confirma si el defecto es explotable pero solo ve lo que el sistema expone; el SCA cubre el código de terceros. Por eso un hallazgo estático se trata como hipótesis hasta que una prueba dinámica lo confirma.</p>
<h2>3.4 Criterios de aceptación</h2>
<ul>
<li>Un caso se considera <b>Aprobado</b> solo si cumple todos sus criterios evaluables; si falla uno, es <b>Fallido</b>; si no pudo ejecutarse, <b>No ejecutado</b> (no se informa lo no ejecutado como aprobado).</li>
<li><b>Criterio de salida (gate):</b> ningún caso P1 (PT-SEG-001, 002, 008 y 009) puede quedar sin aprobar.</li>
<li>Rendimiento: p95 &lt; 300 ms en operaciones CRUD y &lt; 1 % de errores; 200 usuarios sin caída del servicio.</li>
<li>Seguridad: 0 secretos en el código, 0 hallazgos SAST y SCA de severidad alta o crítica, 0 alertas ZAP de riesgo alto.</li>
<li>Accesibilidad: Lighthouse sin incidencias críticas ni serias de axe; contraste ≥ 4,5:1.</li>
</ul>
<h2>3.5 Recursos y cronograma</h2>
{tabla(['Recurso', 'Detalle'], [
    ['Equipo', 'Tres integrantes; todos ejecutan y defienden el flujo completo.'],
    ['Infraestructura', 'Equipo con Docker Desktop; stack atlas-frontend, atlas-backend y atlas-postgres; Chrome.'],
    ['Software de prueba', 'Python 3, k6, Semgrep, Gitleaks, Trivy, OWASP ZAP, SonarQube Community (contenedores Docker).'],
    ['Documentos', 'ERS v2.0, pauta del ET, matriz de trazabilidad (30 casos base / 42 requerimientos), guía de levantamiento Docker.']])}
{tabla(['Fecha', 'Actividad', 'Responsable'], [
    ['11-dic', 'Re-ejecución del plan completo sobre la versión corregida; consolidación y gate.', 'Equipo'],
    ['12-dic', 'Incorporar el ERS v2.0, ajustar los casos y ejecutarlos sobre la versión disponible de Atlas.', 'Equipo'],
    ['13–14-dic', 'Análisis de hallazgos, redacción del informe y de las propuestas de mejora.', 'Equipo'],
    ['15-dic', 'Revisión cruzada del informe y de la presentación.', 'Equipo'],
    ['16-dic', 'Ensayo cronometrado de la presentación (10 min + 5 min de preguntas).', 'Equipo'],
    ['17-dic', 'Entrega en AVA (23:59) y presentación (19:00, sala LPC-1).', 'Equipo']])}
<h2>3.6 Reajustes respecto del plan anterior</h2>
<ul>
<li>Se agregó la prueba de <b>regresión</b> de los 12 incidentes y un criterio de salida automatizado.</li>
<li>Se actualizaron los criterios de PT-SEG-001 (política de contraseñas de 12 o más caracteres), PT-SEG-002 (rol dentro del JWT), PT-SEG-008 (ataque con el secreto por defecto publicado) y PT-SEG-009 (fuga solo si se exponen acciones de otra empresa).</li>
<li>Se automatizó la ejecución completa (scripts y pipeline) y se incorporó <b>SCA e imágenes</b> (Trivy) y detección de secretos (Gitleaks).</li>
<li>Los datos de prueba y los secretos se generan por ejecución; la evidencia no incluye secretos.</li>
</ul>
<p>Reajustes derivados del ERS v2.0:</p>
<ul>
<li>Se agregan PT-FUNC-012 (bloqueo de intentos, RF-1.3), PT-FUNC-013 (múltiples documentos, RF-5.2) y PT-USAB-004 (validaciones directas, NFR-USAB-4).</li>
<li>PT-FUNC-009 deja de medir el enlace compartido (RF-5.5 eliminado) y PT-FUNC-001 pasa a verificar varios archivos por contrato.</li>
<li>El criterio de límite de intentos de PT-SEG-005 se complementa con PT-FUNC-012, que mide el requerimiento con su umbral exacto (5 intentos, 15 minutos).</li>
</ul>
"""


PROC = {
    'PT-USAB-004': 'En el navegador (Chrome headless): completar el registro con un correo sin arroba y una contraseña débil, y el formulario de cliente con el nombre vacío y con un correo inválido; medir los mensajes en pantalla por campo, los atributos aria-invalid y las solicitudes enviadas al servidor.',
    'PT-FUNC-012': 'Registrar un usuario ficticio; enviar 5 inicios de sesión con contraseña incorrecta; enviar el sexto con la contraseña correcta; verificar que otro usuario inicia sesión; el desbloqueo a los 15 minutos queda como verificación aparte.',
    'PT-FUNC-013': 'Crear un cliente y un contrato con dos archivos PDF en la misma solicitud (probando los campos file, files y documentos); contar los documentos asociados al contrato en la base de datos.',
    'PT-NEW-001': 'Insertar un usuario ficticio con la contraseña en texto plano; reiniciar el backend; consultar el hash; comparar el hash del administrador antes y después; iniciar sesión con la contraseña original.',
    'PT-NEW-002': 'Iniciar el contenedor del backend sin JWT_SECRET, con un secreto corto, con un secreto prohibido y con uno robusto de 64 caracteres; revisar estado de salida y registro.',
    'PT-NEW-003': 'Ejecutar <code>id -u</code> dentro de los contenedores del backend y del frontend y revisar los puertos en escucha de nginx.',
    'PT-SEG-001': 'Revisar la dependencia de hashing en el backend; consultar los hashes de la tabla de usuarios; registrar tres usuarios por API (contraseña débil «abc», sin símbolo y conforme a la política).',
    'PT-SEG-002': 'Iniciar sesión como editor; inspeccionar el JWT; intentar 7 operaciones de escritura (crear, editar y eliminar clientes, contratos y usuarios).',
    'PT-SEG-008': 'Leer el secreto JWT efectivo del contenedor; firmar un token con el secreto por defecto publicado; probar firma alterada, alg=none y token expirado.',
    'PT-SEG-009': 'Con el administrador de la empresa B, intentar leer y modificar 9 recursos de la empresa A (clientes, contratos, archivos, auditoría), con y sin token.',
    'PT-FUNC-010': 'Ejecutar acciones críticas (crear, editar, eliminar, subir y descargar documento) y consultar la auditoría con y sin token.',
    'PT-FUNC-001': 'Crear cliente, contrato y adjuntar documento; probar un ejecutable, un archivo de 30 MB y un cliente inexistente; revisar dónde se almacena el binario.',
    'PT-SEG-005': 'Enviar cargas SQLi y XSS, revisar cabeceras de seguridad, CORS y límite de intentos de autenticación.',
    'PT-PERF-001': 'k6: 20 usuarios virtuales durante 2 minutos (CRUD) y 30 inicios de sesión secuenciales; umbral p95 &lt; 300 ms y errores &lt; 1 %.',
    'PT-DIS-001': 'Detener el backend y verificar el reinicio; generar respaldo con pg_dump; restaurar en una base vacía y comparar los conteos por tabla; buscar la política de respaldo en el repositorio.',
}


def s4():
    out = ['<h1>4. Diseño de casos de pruebas</h1>',
           '<p>Se presentan los casos nuevos diseñados en esta iteración y los casos priorizados del plan base, actualizados con criterios de regresión. Cada caso indica el requerimiento que lo origina, las entradas o pasos, y los criterios con su resultado esperado y el obtenido en la ejecución. El plan completo (30 casos) está en el Anexo A.</p>',
           '<h2>4.1 Casos nuevos de esta iteración</h2>',
           '<p>Verifican controles que no existían en la versión evaluada en EP3 y que se introdujeron con la corrección. No forman parte de los 30 casos del plan base.</p>']
    for cid, c in sorted(NUEVOS.items()):
        filas = [[x['texto'], str(x['detalle']).replace('\n', ' ')[:150] or '—', '✔' if x['cumple'] else '✘'] for x in c['criterios']]
        out.append(f"<h3>{cid} — {esc(c['titulo'])} · {ver(c['veredicto'])}</h3>")
        out.append(f"<p><b>Requerimiento:</b> {esc(c.get('req', ''))} · <b>Tipo:</b> {esc(c.get('tipo', ''))}.<br><b>Entradas / pasos:</b> {PROC[cid]}</p>")
        out.append(tabla(['Resultado esperado (criterio)', 'Resultado obtenido', 'Cumple'], filas))
    out.append('<h2>4.2 Casos del plan base actualizados (regresión)</h2>')
    for cid in ['PT-SEG-001', 'PT-SEG-002', 'PT-SEG-008', 'PT-SEG-009', 'PT-FUNC-010', 'PT-FUNC-001', 'PT-SEG-005', 'PT-PERF-001', 'PT-DIS-001']:
        c = N[cid]
        filas = []
        for x in c['criterios']:
            det = str(x['detalle']).replace('\n', ' ')[:150]
            filas.append([x['texto'], det or '—', '✔' if x['cumple'] else ('—' if x['cumple'] is None else '✘')])
        out.append(f"<h3>{cid} — {esc(c['titulo'])} · {ver(c['veredicto'])}</h3>")
        out.append(f"<p><b>Requerimiento:</b> {esc(c.get('req', ''))} · <b>Tipo:</b> {esc(c.get('tipo', ''))}.<br><b>Entradas / pasos:</b> {PROC[cid]}</p>")
        out.append(tabla(['Resultado esperado (criterio)', 'Resultado obtenido', 'Cumple'], filas))
    out.append('<h2>4.3 Casos para los cambios del ERS v2.0</h2>')
    out.append('<p>Casos diseñados a partir de los requerimientos nuevos o modificados del ERS v2.0 y ejecutados sobre la versión disponible de Atlas (<code>CodigoFuenteA</code>). Los tres resultan Fallidos porque esa versión no implementa los requerimientos nuevos: es un hallazgo del sistema, no un error de la prueba.</p>')
    for cid, c in sorted(ERS2.items()):
        filas = [[x['texto'], str(x['detalle']).replace('\n', ' ')[:150] or '—', '✔' if x['cumple'] else ('—' if x['cumple'] is None else '✘')] for x in c['criterios']]
        out.append(f"<h3>{cid} — {esc(c['titulo'])} · {ver(c['veredicto'])}</h3>")
        out.append(f"<p><b>Requerimiento:</b> {esc(c.get('req', ''))} · <b>Tipo:</b> {esc(c.get('tipo', ''))}.<br><b>Entradas / pasos:</b> {PROC[cid]}</p>")
        out.append(tabla(['Resultado esperado (criterio)', 'Resultado obtenido', 'Cumple'], filas))
    return '\n'.join(out)


def s5():
    return f"""
<h1>5. Ejecución de pruebas</h1>
<h2>5.1 Entorno y procedimiento</h2>
<p>El sistema se levantó con Docker Compose (<code>docker compose up -d</code>) a partir del código corregido, con secretos aleatorios generados para la ejecución (<code>.env</code> no versionado). Antes de cada tanda se reinició la base al estado semilla (<code>docker compose down -v</code>) para que los resultados no dependieran de datos de una corrida anterior. Todas las pruebas se ejecutaron solo contra el entorno local, con datos ficticios.</p>
<h2>5.2 Automatización y controles de seguridad integrados</h2>
<p>La ejecución está automatizada: un script de API ejecuta 21 casos funcionales y de seguridad, k6 ejecuta las pruebas de carga, los escáneres corren en contenedores y un consolidador reúne los resultados en un único archivo del que se alimenta el criterio de salida. El mismo flujo está definido como pipeline en GitHub Actions (<code>ci-cd.yml</code> y <code>devsecops.yml</code>) y como script local (<code>pipeline_local.sh</code>).</p>
{figura('diagrama_controles_automatizados.png', 'Figura 2. Integración de controles de seguridad automatizados en el ciclo de desarrollo, con la norma que verifica cada etapa.')}
{tabla(['Ejecución', 'Duración medida', 'Resultado'], [
    ['Script de API (21 casos de funcionalidad y seguridad)', '≈ 1 min 13 s', '10 aprobados, 11 fallidos'],
    ['k6 — PT-PERF-001 (20 usuarios, 2 min + 30 inicios de sesión)', '2 min 13 s', 'p95 de GET /clientes 4,14 s (umbral 300 ms)'],
    ['k6 — PT-PERF-003 (200 usuarios, 5 min)', '5 min 10 s', '32.602 peticiones, 0 % de fallos'],
    ['Gitleaks, Semgrep y Trivy sobre el código', 'segundos por escáner', '0, 0 y 0 hallazgos'],
    ['OWASP ZAP baseline (frontend y API)', 'minutos', '1 alerta alta, 5 medias'],
    ['Interfaz: axe-core, Lighthouse y emulación de 4 resoluciones (3 casos)', '3 min 28 s', '3 fallidos'],
    ['Casos nuevos PT-NEW-001 a 003 (migración, JWT_SECRET, contenedores sin root)', 'pocos minutos', '3 aprobados'],
    ['Casos del ERS v2.0: PT-FUNC-012, PT-FUNC-013 y PT-USAB-004', 'pocos minutos', '3 fallidos']])}
<p>Durante la ejecución se corrigieron aspectos del arnés de pruebas que no corresponden a defectos del sistema: los scripts se adaptaron para ejecutarse en Windows, y los casos PT-SEG-008 y PT-SEG-009 se ajustaron para medir el ataque real (token firmado con el secreto por defecto publicado) y la fuga real de datos entre empresas. Cada ajuste se versionó en el repositorio.</p>
<h2>5.3 Registro de resultados</h2>
<p>Cada caso genera un archivo de evidencia con los pasos, los datos de entrada y los criterios evaluados; el consolidador produce <code>resultados_ejecucion.json</code> y <code>resumen_ejecucion.md</code>. Resultado de la ejecución: <b>{cuenta(N, 'Aprobado')} casos aprobados, {cuenta(N, 'Fallido')} fallidos y {cuenta(N, 'No ejecutado')} no ejecutados</b>, de 30 (en la iteración anterior: {cuenta(O, 'Aprobado')}, {cuenta(O, 'Fallido')} y {cuenta(O, 'No ejecutado')}). Además se ejecutaron los 3 casos nuevos de la sección 4.1 ({sum(1 for c in NUEVOS.values() if c['veredicto'] == 'Aprobado')} aprobados) y los 3 casos del ERS v2.0 de la sección 4.3 ({sum(1 for c in ERS2.values() if c['veredicto'] == 'Fallido')} fallidos). En total son {len(CASOS) + len(NUEVOS) + len(ERS2)} casos: {cuenta(N, 'Aprobado') + sum(1 for c in NUEVOS.values() if c['veredicto'] == 'Aprobado')} aprobados, {cuenta(N, 'Fallido') + sum(1 for c in ERS2.values() if c['veredicto'] == 'Fallido')} fallidos y {cuenta(N, 'No ejecutado')} no ejecutados.</p>
<p><b>Versión evaluada.</b> Se evaluó <code>CodigoFuenteA</code> en su versión corregida (commit <code>fd1671e</code> y posteriores), que es el código de Atlas disponible para este grupo: en el apartado del examen transversal de AVA se publicaron las pautas, el ERS del Caso A y la guía de levantamiento Docker, pero no un archivo de código distinto. El ERS v2.0 describe funcionalidades que esta versión aún no implementa (RF-1.3 y RF-5.2 múltiple), por lo que los casos derivados de esos cambios se informan como hallazgos.</p>
"""


INC = [
    ('INC-01', 'Crítico', 'Sin control de rol en el backend', 'Cerrado', 'PT-SEG-002: 0 de 7 escrituras exitosas con rol editor (403).'),
    ('INC-02', 'Crítico', 'Contraseñas en texto plano', 'Cerrado', 'PT-SEG-001: 6 de 6 hashes bcrypt; la política rechaza contraseñas débiles.'),
    ('INC-03', 'Crítico', 'Sin aislamiento entre empresas', 'Cerrado', 'PT-SEG-009: 0 de 9 accesos permitidos.'),
    ('INC-04', 'Crítico', 'Secreto JWT por defecto', 'Cerrado', 'PT-SEG-008: 6 de 6; token con el secreto por defecto rechazado (401).'),
    ('INC-05', 'Grave', 'Auditoría expuesta sin autenticación', 'Parcial', '`GET /auditoria` sin token responde 401; las descargas de documentos siguen sin auditarse.'),
    ('INC-06', 'Grave', 'Archivos sin validación; binarios en la BD', 'Abierto', 'PT-FUNC-001: se aceptan .exe y 30 MB; el documento queda en la base.'),
    ('INC-07', 'Grave', 'Retardo artificial de 4 s', 'Abierto', 'PT-PERF-001: p95 de 4,14 s en GET /clientes y 4,28 s en el login.'),
    ('INC-08', 'Grave', 'Credenciales por defecto', 'Cerrado', 'PT-SEG-007: 0 secretos por defecto; Gitleaks y Semgrep sin hallazgos.'),
    ('INC-09', 'Moderado', 'Sin paginación y borrado físico', 'Abierto', 'PT-FUNC-008: el listado devuelve todo; el registro se elimina de la BD.'),
    ('INC-10', 'Moderado', 'Accesibilidad y responsividad insuficientes', 'Abierto', 'PT-USAB-001: Lighthouse 89 en /clientes y /contratos, 4 botones sin nombre y contraste insuficiente; PT-COMP-001: menú de 239 px en móvil y contenido recortado.'),
    ('INC-11', 'Moderado', 'Dependencias vulnerables y bugs de frontend', 'Parcial', 'Trivy: 0 hallazgos (multer 2.x); los bugs de SonarQube no se re-midieron.'),
    ('INC-12', 'Leve', 'Cabecera X-Powered-By: Express', 'Abierto', 'PT-SEG-005 y ZAP (API).'),
    ('NUEVO', 'Alto (ZAP)', 'nginx con vulnerabilidades conocidas', 'Por verificar', 'ZAP en el frontend (nginx/1.31.7); contrastar con el aviso del proveedor.'),
    ('ERS-1', 'Grave', 'Sin bloqueo tras intentos fallidos (RF-1.3)', 'Abierto', 'PT-FUNC-012: la sexta solicitud con la contraseña correcta devuelve 200.'),
    ('ERS-2', 'Moderado', 'Un solo documento por contrato (RF-5.2)', 'Abierto', 'PT-FUNC-013: dos archivos en la misma solicitud provocan HTTP 500.'),
    ('ERS-3', 'Moderado', 'Validaciones sin mensajes por campo (NFR-USAB-4)', 'Abierto', 'PT-USAB-004: 0 campos con mensaje de error o aria-invalid; solo avisos generales y burbujas nativas del navegador; la contraseña débil avanza al paso 2.'),
]


def s6():
    filas = []
    for k in CASOS:
        a = O.get(k, {}).get('veredicto', '—')
        b = N[k]['veredicto']
        filas.append([k, N[k].get('titulo', '')[:58], ver(a), ver(b), resumen_crit(O.get(k, {}).get('criterios', [])) + ' → ' + resumen_crit(N[k].get('criterios', []))])
    def estado(d):
        cls = {'Cerrado': 'ok', 'Abierto': 'no'}.get(d, 'na')
        return f'<span class="{cls}">{esc(d)}</span>'
    inc = [[a, b, c, estado(d), re.sub('`', '', e)] for a, b, c, d, e in INC]
    return f"""
<h1>6. Resultados, evidencias y capturas de pruebas efectuadas</h1>
<h2>6.1 Resultados por caso</h2>
<p>Resumen: <b>{cuenta(N, 'Aprobado')} aprobados, {cuenta(N, 'Fallido')} fallidos, {cuenta(N, 'No ejecutado')} no ejecutados</b>. El gate de liberación resulta <b>APROBADO</b>: los cuatro casos críticos (PT-SEG-001, 002, 008 y 009) pasaron de Fallido a Aprobado. Los 3 casos nuevos (PT-NEW-001 a 003) se informan aparte y también resultan aprobados. Los 3 casos del ERS v2.0 (PT-FUNC-012, PT-FUNC-013 y PT-USAB-004) resultan Fallidos porque la versión evaluada no implementa RF-1.3 ni RF-5.2 múltiple y no valida los campos con mensajes propios (NFR-USAB-4); se informan aparte de los 30 casos del plan base.</p>
{tabla(['Caso', 'Título', 'Anterior', 'Actual', 'Criterios (antes → ahora)'], filas)}
<p>Los casos de interfaz (PT-USAB-001, PT-PERF-002 y PT-COMP-001) se ejecutaron con Chrome headless, axe-core y Lighthouse y siguen fallando (sección 6.5). Los casos PT-USAB-002, PT-USAB-003 y PT-COMP-002 requieren personas y otros navegadores y quedan fuera de alcance: se informan como no ejecutados.</p>
<h2>6.2 Evidencias y capturas</h2>
{figura('cap_log_rbac.png', 'Figura 3. Evidencia de PT-SEG-002 (RBAC): el rol editor recibe 403 en todas las escrituras (archivo Evidencias/PT-SEG-002_01_rbac.txt).')}
{figura('cap_log_hash.png', 'Figura 4. Evidencia de PT-SEG-001: hashes bcrypt en la base y política de contraseñas aplicada en el backend.')}
{figura('cap_swagger_docs.png', 'Figura 5. Documentación OpenAPI de la API en /docs, usada como base de la cobertura de endpoints (PT-FUNC-011).', '88%')}
{figura('cap_zap_frontend.png', 'Figura 6. Informe de OWASP ZAP baseline sobre el frontend (Evidencias/zap/zap_frontend.html).', '88%')}
{figura('cap_movil_clientes.png', 'Figura 7. PT-COMP-001: pantalla de clientes a 390 × 844 px; el menú lateral ocupa 239 px y recorta el contenido (Evidencias/PT-COMP-001_390x844_clientes.png).', '34%')}
<h2>6.3 Análisis estático y de dependencias</h2>
{tabla(['Herramienta', 'Iteración anterior', 'Esta iteración'], [
    ['Gitleaks (secretos)', '0', '0'], ['Semgrep (SAST)', '2 hallazgos', '0'], ['Trivy (HIGH/CRITICAL)', '15', '0'],
    ['OWASP ZAP baseline', '0 altas, 5 medias', '1 alta, 5 medias, 10 bajas'],
    ['SonarQube', '4 vulnerabilidades, 25 bugs, 9 code smells', 'No re-ejecutado']])}
<p>El hallazgo alto de ZAP («nginx Version with Known Vulnerabilities») es nuevo porque cambió la imagen base del frontend. ZAP lo infiere de la cabecera <code>Server</code> y puede haber correcciones retroportadas, por lo que debe contrastarse con el aviso del proveedor. Las alertas medias restantes (sin CSP, sin cabecera anti-clickjacking, sin Subresource Integrity y CORS abierto) ya existían.</p>
<h2>6.4 Rendimiento</h2>
<p>PT-PERF-001: <code>GET /clientes</code> p95 = 4,14 s y <code>POST /login</code> p95 = 4,28 s frente al umbral de 300 ms; POST, PUT y DELETE cumplen (p95 ≤ 55 ms); 0 % de errores. El retardo de 4 s es artificial y sigue en el código. PT-PERF-003: con 200 usuarios concurrentes se procesaron 32.602 peticiones con 0 % de fallos y el servicio siguió disponible.</p>
<h2>6.5 Usabilidad, accesibilidad y compatibilidad</h2>
{tabla(['Página', 'Lighthouse accesibilidad', 'LCP (móvil simulado)', 'Incidencias críticas o serias de axe'], [
    ['/login', '96', '0,77 s', 'contraste (1 nodo)'], ['/registro', '95', '0,02 s', 'contraste (1 nodo)'],
    ['/home', '91', '2,79 s', 'contraste (3 nodos), lista mal formada (1)'],
    ['/clientes', '89', '2,55 s', 'botones sin nombre (4), lista mal formada (1)'],
    ['/contratos', '89', '2,55 s', 'botones sin nombre (4), contraste (2), lista mal formada (1)']])}
<p>PT-USAB-001 incumple 4 de 5 criterios: Lighthouse bajo 90 en dos páginas, 18 nodos críticos o serios en axe, 7 nodos con contraste insuficiente y 52 de 75 elementos interactivos menores de 44 px (la fuente base de 14 px sí supera el mínimo de 12 px). PT-PERF-002: la página de inicio autenticada tarda 2,79 s en el LCP frente al umbral de 2 s. PT-COMP-001: en 11 de 28 combinaciones de página y resolución hay contenido fuera del viewport; en móviles el menú lateral ocupa 239 px y hay 185 elementos táctiles menores de 44 px. No se hizo la prueba con adultos mayores reales (criterio no evaluado).</p>
<h2>6.6 Incidentes y estado</h2>
{tabla(['ID', 'Criticidad', 'Incidente', 'Estado', 'Evidencia'], inc)}
<p>Incidentes funcionales: INC-05, 06, 09. No funcionales: INC-07, 10. De seguridad: INC-01 a 04, 08, 11, 12 y el hallazgo de nginx. Normativos y legales: INC-01 a 04 y 08 comprometían el deber de cuidado de la Ley 19.628 art. 11 (datos personales sin protección suficiente); INC-10 compromete la Ley 20.422; los cuatro críticos están cerrados.</p>
<h2>6.7 Hallazgos que siguen abiertos desde la iteración anterior</h2>
<p>Cierre de sesión sin revocación del token (PT-FUNC-003), ausencia de TLS y de redirección a HTTPS (PT-SEG-003), número de cuenta legible en la base de datos (PT-SEG-004), ausencia de cabeceras de seguridad y de límite de intentos de login, y CORS abierto (PT-SEG-005), errores con detalle interno (PT-SEG-006), falta de política de privacidad visible (PT-SEG-007), falta de procedimiento de respaldo documentado (PT-DIS-001) y ausencia de la función de enlace compartido (PT-FUNC-009).</p>
"""


def s7():
    return f"""
<h1>7. Propuesta de mejora</h1>
<h2>7.1 Mejoras priorizadas</h2>
{tabla(['#', 'Mejora', 'Incidente', 'Norma o estándar', 'Prioridad'], [
    ['M1', 'Publicar solo por HTTPS: TLS 1.2+ y redirección 301; agregar HSTS.', 'PT-SEG-003', 'Ley 19.628 art. 11; OWASP A02', 'Alta'],
    ['M2', 'Cifrar en reposo el número de cuenta y los datos bancarios (cifrado a nivel de columna o de aplicación) y aplicar minimización.', 'PT-SEG-004', 'Ley 19.628; Ley 21.719', 'Alta'],
    ['M3', 'Agregar cabeceras de seguridad (CSP, X-Content-Type-Options, anti-clickjacking, Referrer-Policy), restringir CORS a orígenes autorizados, ocultar X-Powered-By y la versión de nginx; fijar la imagen base.', 'PT-SEG-005; ZAP', 'OWASP A05', 'Alta'],
    ['M4', 'Validar tipo y tamaño de archivo, guardar los documentos fuera de la base de datos y auditar también las descargas.', 'INC-06, INC-05', 'RF-5.2, 5.3; RF-6.1', 'Alta'],
    ['M5', 'Eliminar el retardo artificial de 4 s y medir de nuevo con k6 hasta cumplir p95 < 300 ms.', 'INC-07', 'ISO/IEC 25010 eficiencia', 'Alta'],
    ['M6', 'Límite de peticiones por IP en el inicio de sesión y revocación de tokens al cerrar sesión (el bloqueo por cuenta es M13).', 'PT-SEG-005, PT-FUNC-003', 'OWASP A07', 'Media'],
    ['M7', 'Paginación del listado y eliminación lógica de clientes; manejo de errores sin detalle interno.', 'INC-09; PT-SEG-006', 'RF-4.2; OWASP A09', 'Media'],
    ['M8', 'Publicar política de privacidad y consentimiento; documentar la gestión de derechos de los titulares.', 'PT-SEG-007', 'Ley 19.628 art. 4; Ley 21.719', 'Media'],
    ['M9', 'Corregir la accesibilidad (nombres en botones, contraste, objetivos táctiles ≥ 44 px) y evaluar con adultos mayores.', 'INC-10', 'Ley 20.422; WCAG 2.1 AA', 'Media'],
    ['M10', 'Definir y probar el procedimiento de respaldo y recuperación (RPO y RTO).', 'PT-DIS-001', 'ISO 27001 A.8.13; NFR-DIS-1, 2', 'Media'],
    ['M11', 'Incorporar pruebas unitarias y de integración al repositorio y ejecutarlas en el pipeline de CI.', 'Sin pruebas en el código', 'ISO/IEC 25010 mantenibilidad; ISO 27001 A.8.29', 'Media'],
    ['M12', 'Encadenar la publicación de imágenes (ci-cd.yml) al resultado del gate de devsecops.yml y exigirlo como verificación obligatoria en la rama main.', 'Gate sin efecto sobre el CD', 'ISO 27001 A.8.32; A.8.29', 'Media'],
    ['M13', 'Implementar el bloqueo temporal de la cuenta tras 5 intentos fallidos durante 15 minutos, con mensaje claro y registro en auditoría.', 'ERS-1 (RF-1.3)', 'OWASP A07; ISO 27001 A.8.5', 'Alta'],
    ['M14', 'Permitir varios documentos por contrato y validarlos uno a uno (tipo, tamaño, almacenamiento).', 'ERS-2 (RF-5.2)', 'RF-5.2, 5.3', 'Media'],
    ['M15', 'Mostrar errores por campo en los formularios (texto de ayuda y aria-invalid) y advertir la contraseña débil antes de avanzar.', 'ERS-3 (NFR-USAB-4)', 'WCAG 3.3.1 y 3.3.3; Ley 20.422', 'Media']])}
<h2>7.2 Plan de mantenimiento</h2>
<p>El mantenimiento preserva la calidad, la seguridad y el cumplimiento durante el ciclo de vida del producto. Se organiza según los cuatro tipos de mantenimiento de ISO/IEC 14764 y el proceso de mantenimiento de ISO/IEC/IEEE 12207, y se apoya en los controles automatizados descritos en la sección 5, de modo que cada cambio se verifique con el mismo plan de pruebas.</p>
{tabla(['Tipo', 'Actividad', 'Frecuencia / plazo', 'Control automatizado', 'Estándar'], [
    ['Correctivo', 'Corregir incidentes según criticidad: críticos en 48 h, graves en 7 días, moderados en 30 días; cada corrección se cierra con su caso de regresión.', 'Por incidente', 'Gate (gate.py) y pipeline de CI', 'ISO 27001 A.8.8; ISO/IEC 14764'],
    ['Preventivo', 'Actualizar dependencias e imágenes base, rotar secretos y claves, escanear secretos, SAST y SCA.', 'Dependabot semanal (npm) y mensual (Docker y Actions); escaneos en cada push o PR; rotación trimestral', 'Dependabot, Gitleaks, Semgrep, Trivy', 'ISO 27001 A.8.8, A.8.28; OWASP A06'],
    ['Adaptativo', 'Adecuar el sistema a cambios del entorno: normativa (Ley 21.719, que rige desde el 15 de octubre de 2027), versiones de navegadores y de Node.js, ventanas de mantenimiento y migraciones seguras (NFR-DIS-2).', 'Semestral y ante cambios normativos', 'Pruebas de compatibilidad y de migración', 'ISO 27001 A.8.32; NFR-DIS-2'],
    ['Perfectivo', 'Mejorar rendimiento, accesibilidad y usabilidad según métricas.', 'Por iteración', 'k6, Lighthouse, axe', 'ISO/IEC 25010'],
    ['Continuidad', 'Respaldo diario de la base, prueba de restauración mensual y registro de resultados; objetivo propuesto: RPO ≤ 24 h y RTO ≤ 2 h, coherente con la disponibilidad del 99,5 % (3,6 h al mes).', 'Diario / mensual', 'Prueba de restauración automatizada (PT-DIS-001)', 'ISO 27001 A.8.13; NFR-DIS-1']])}
<h3>Análisis del plan frente a calidad, seguridad y cumplimiento</h3>
{tabla(['Dimensión', 'Cómo la preserva el plan', 'Indicador', 'Riesgo si no se mantiene'], [
    ['Calidad', 'Regresión automatizada en cada cambio y mejoras perfectivas de rendimiento y accesibilidad.', '% de casos aprobados; p95 de la API; puntaje de accesibilidad', 'Degradación progresiva (hoy el p95 ya es 14 veces el umbral) y regresiones de defectos corregidos.'],
    ['Seguridad', 'Gestión de vulnerabilidades, rotación de secretos y escaneos continuos de código, dependencias e imágenes.', 'Vulnerabilidades abiertas por severidad; tiempo de remediación', 'Dependencias con CVE sin parchar (p. ej. multer 1.x en la iteración anterior) y secretos antiguos.'],
    ['Cumplimiento normativo', 'Revisión semestral del marco legal, auditoría de registros y respaldo con restauración probada.', 'Casos normativos aprobados (PT-SEG-004 y 007); resultado de la restauración', 'Cambios legales no incorporados y datos personales sin protección o sin posibilidad de recuperación.']])}
{tabla(['Fase del ciclo de vida', 'Qué mantiene el plan'], [
    ['Desarrollo y pruebas', 'Pipeline de CI con compilación, escaneos y regresión en cada pull request.'],
    ['Despliegue', 'Gate que rechaza el cambio si falla un caso P1; hoy la publicación de imágenes no depende de él (mejora M12).'],
    ['Operación', 'Respaldo diario, restauración mensual, registros de auditoría y vigilancia de disponibilidad.'],
    ['Retiro de datos', 'Eliminación y conservación de datos de clientes según la política de privacidad y los derechos de los titulares.']])}
{tabla(['Rol', 'Responsabilidad'], [
    ['Desarrollo', 'Corregir incidentes y escribir el caso de regresión de cada corrección.'],
    ['Calidad y seguridad', 'Ejecutar el plan, evaluar el gate y mantener la matriz de trazabilidad.'],
    ['Operaciones', 'Respaldos, parches de imágenes, rotación de secretos y disponibilidad.'],
    ['Responsable de cumplimiento', 'Revisión del marco legal y de los registros de tratamiento de datos personales.']])}
<p><b>Evaluación del plan.</b> Fortalezas: se apoya en controles que ya existen en el repositorio (workflows de CI, Dependabot, gate y scripts de prueba), cada actividad tiene un indicador y cada plazo se vincula a la criticidad del incidente. Limitaciones: el código de Atlas no tiene pruebas unitarias, la prueba de restauración existe como script (PT-DIS-001) pero aún no se ejecuta de forma programada y los roles deben asignarse a personas concretas; los plazos y los objetivos de RPO y RTO son propuestas del equipo, no exigencias de una norma, y deben validarse con el cliente.</p>
<p><b>Gobierno del cambio.</b> Todo cambio entra por pull request con revisión; el versionado es semántico y existe un registro de cambios; la matriz de trazabilidad se actualiza con cada requerimiento nuevo y se agrega al menos un caso por cada defecto corregido. <b>Métricas de seguimiento:</b> tiempo medio de remediación por criticidad, número de vulnerabilidades abiertas por severidad, porcentaje de casos aprobados, cobertura de requerimientos, disponibilidad mensual y resultado de la prueba de restauración. <b>Cumplimiento normativo:</b> revisión semestral del marco legal y registro de actividades de tratamiento de datos personales.</p>
"""


def s8():
    return f"""
<h1>8. Conclusiones sobre calidad, seguridad y cumplimiento normativo</h1>
<p><b>Calidad.</b> Con respecto a ISO/IEC 25010, la <i>seguridad funcional</i> mejoró de forma sustancial: los casos aprobados pasaron de {cuenta(O, 'Aprobado')} a {cuenta(N, 'Aprobado')} de 30. La <i>eficiencia</i> sigue incumpliendo el umbral del ERS (p95 de 4 s frente a 300 ms) por un retardo artificial en el código, aunque el sistema soporta 200 usuarios concurrentes sin fallos. La <i>usabilidad</i> y la <i>compatibilidad</i> se re-evaluaron y siguen incumpliendo: accesibilidad Lighthouse de 89 a 96 según la página (umbral 90), botones sin nombre, contraste insuficiente y un menú lateral que ocupa 239 px en pantallas móviles de 360 a 390 px.</p>
<p><b>Seguridad.</b> Los cuatro riesgos críticos de la iteración anterior (contraseñas en texto plano, ausencia de control de rol, falta de aislamiento entre empresas y secreto JWT por defecto) están cerrados y verificados con casos de regresión. Los escáneres de secretos, SAST y dependencias no reportan hallazgos. Persisten brechas de severidad grave o inferior: comunicación sin TLS, datos bancarios sin cifrar en reposo, cabeceras de seguridad ausentes, validación insuficiente de archivos y un hallazgo alto de ZAP sobre la versión de nginx.</p>
<p><b>Cumplimiento normativo.</b> Se cumple el deber de cuidado en lo relativo al almacenamiento de credenciales y al control de acceso (Ley 19.628 art. 11), pero el cumplimiento sigue incompleto en cifrado de datos bancarios, comunicación segura, política de privacidad y consentimiento, y procedimiento de respaldo. En accesibilidad (Ley 20.422) el cumplimiento es insuficiente: PT-USAB-001 y PT-USAB-004 resultan fallidos.</p>
<p><b>Decisión.</b> Con los críticos cerrados el gate de liberación no bloquea, pero se recomienda una <b>liberación condicionada</b>: antes de operar con datos reales deben resolverse TLS, cifrado en reposo y cabeceras de seguridad (M1 a M3) la validación de archivos (M4) y el bloqueo de la cuenta tras intentos fallidos (M13). Las pruebas automatizadas permiten repetir esta verificación en cada cambio y sostener la calidad en el tiempo mediante el plan de mantenimiento propuesto.</p>
<p><b>Limitaciones.</b> La ejecución se hizo sobre la versión disponible del equipo, no sobre un código distinto publicado por el docente. Sin pruebas con usuarios reales (PT-USAB-002 y 003), sin compatibilidad en otros navegadores (PT-COMP-002) y SonarQube sin repetir. Las pruebas se realizaron solo en el entorno local, con datos ficticios, conforme a la Ley 21.459.</p>
<p><b>Frente al ERS v2.0.</b> La versión evaluada no implementa el bloqueo temporal tras 5 intentos fallidos (RF-1.3) ni acepta varios documentos por contrato (RF-5.2), y sus formularios no muestran errores por campo (NFR-USAB-4). Son brechas de conformidad con el ERS vigente y se priorizan en las mejoras M13, M14 y M15.</p>
"""


def s9():
    cobertura = [[k, N[k].get('titulo', '')[:50], N[k].get('req', ''), N[k].get('tipo', '')] for k in CASOS]
    cobertura += [[k + ' (nuevo)', v['titulo'][:50], v.get('req', ''), v.get('tipo', '')] for k, v in sorted(NUEVOS.items())]
    cobertura += [[k + ' (ERS v2.0)', v['titulo'][:50], v.get('req', ''), v.get('tipo', '')] for k, v in sorted(ERS2.items())]
    return f"""
<h1>9. Anexos</h1>
<h2>Anexo A. Plan de casos y trazabilidad con requerimientos</h2>
{tabla(['Caso', 'Título', 'Requerimientos', 'Tipo'], cobertura)}
<h2>Anexo B. Reproducción de la ejecución</h2>
<p>1) Levantar el sistema: copiar <code>.env.example</code> a <code>.env</code>, completar <code>JWT_SECRET</code> y <code>POSTGRES_PASSWORD</code> y ejecutar <code>docker compose up --build -d</code>. 2) Definir la carpeta de evidencias: <code>ATLAS_EV_DIR=04-ET_Examen_Transversal/Evidencias</code>. 3) Ejecutar <code>ejecutar_api.py</code>, <code>ejecutar_ui.py</code>, <code>ejecutar_dis.py</code>, las pruebas k6, los escáneres y <code>consolidar.py</code>; luego <code>ejecutar_nuevos.py</code> y <code>ejecutar_ers2.py</code> para los casos nuevos. 4) Evaluar el gate: <code>python automatizacion/gate.py 04-ET_Examen_Transversal/Evidencias/resultados_ejecucion.json</code>.</p>
<h2>Anexo C. Fragmentos de código</h2>
<p><b>C.1 Criterio de salida (<code>automatizacion/gate.py</code>).</b> Si algún caso P1 no está Aprobado, el programa termina con código 1 e imprime «GATE: RECHAZADO». En esta ejecución imprime «GATE: APROBADO (sin riesgos críticos abiertos)».</p>
{codigo(extracto(GATE_PY, 'P1 = {', '}'))}
<p style="text-align:left"><b>C.2 Autenticación y autorización del backend (<code>CodigoFuenteA/BACKEND/src/middleware/auth.js</code>).</b> Corrige INC-01 (rol exigido en toda escritura) e INC-04 (secreto obligatorio y robusto, solo HS256).</p>
{codigo(extracto(AUTH_JS, 'const JWT_SECRET', 'expiresIn: "2h" });\n}'))}
{codigo(extracto(AUTH_JS, 'function requireAdminForWrites', '  });\n}'))}
<h2>Anexo D. Referencias</h2>
<ul>
<li>Ley 19.628 sobre protección de la vida privada; Ley 21.719 que regula la protección y el tratamiento de los datos personales; Ley 21.855, que posterga la vigencia de la anterior al 15 de octubre de 2027; Ley 21.459 sobre delitos informáticos; Ley 20.422 sobre igualdad de oportunidades e inclusión de personas con discapacidad.</li>
<li>ISO/IEC 25010:2011, modelo de calidad del producto; ISO/IEC 27001:2022, Anexo A; ISO/IEC 14764, mantenimiento del software; ISO/IEC/IEEE 12207, procesos del ciclo de vida.</li>
<li>OWASP Top 10 (2021) y OWASP ASVS; WCAG 2.1 nivel AA.</li>
<li>Documento de especificación de requerimientos (ERS) de Atlas, versión 2.0 del 24 de junio de 2026 (CreaLab SpA); versión 1.1 del 13 de abril de 2026; pauta de la Evaluación Final Transversal ISY1102.</li>
</ul>
<h2>Anexo E. Evidencias en el repositorio</h2>
<p style="text-align:left">Carpeta <code>04-ET_Examen_Transversal/Evidencias/</code>: un archivo de texto por caso, <code>resultados_ejecucion.json</code>, <code>resumen_ejecucion.md</code>, <code>gate_resultado.txt</code>, informes de ZAP (<code>zap/</code>) y de Gitleaks, Semgrep y Trivy (<code>estatico/herramientas/</code>).</p>
"""


def main():
    diagrama_pipeline()
    captura_log('PT-SEG-002', 'cap_log_rbac.png', 24)
    captura_log('PT-SEG-001', 'cap_log_hash.png', 24)
    cuerpo = portada() + indice() + s1() + s2() + s3() + s4() + s5() + s6() + s7() + s8() + s9()
    doc = f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>ET — Atlas</title><style>{CSS}</style></head><body>{cuerpo}</body></html>'
    src = HERE / '_informe_et.html'
    src.write_text(cortes(doc), encoding='utf-8')
    nombre = 'ET_003V_GRUPO_X.pdf' if FINAL else 'ET_003V_GRUPO_X_BORRADOR.pdf'
    out = HERE / nombre
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={out}', src.as_uri()],
                       capture_output=True, text=True)
    if not out.exists():
        print(r.stderr[-500:])
        sys.exit(1)
    n_pend = len(re.findall(r'class="pend"', doc))
    print(f'Generado: {out}  ({out.stat().st_size // 1024} KB)  · marcas PENDIENTE: {n_pend}')


if __name__ == '__main__':
    main()
