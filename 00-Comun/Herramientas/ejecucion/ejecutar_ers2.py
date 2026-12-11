#!/usr/bin/env python3
"""Casos de prueba para los cambios del ERS v2.0 de Atlas (24-jun-2026).

  PT-FUNC-012  RF-1.3  Bloqueo temporal tras 5 intentos fallidos de inicio de sesión (15 minutos)
  PT-FUNC-013  RF-5.2  Múltiples documentos por contrato
  PT-USAB-004  NFR-USAB-4  Validaciones directas en los campos (Chrome headless; requiere `pip install websockets`)

Están pensados para ejecutarse sobre el código del ET (CodigoFuenteETA). Si el sistema evaluado no implementa el
requerimiento, el caso resulta Fallido: eso es un hallazgo, no un error del script. La ruta de los endpoints puede variar en
otra versión: se configuran con las variables API, RUTA_LOGIN, RUTA_USUARIOS, RUTA_CLIENTES y RUTA_CONTRATOS.

Salida: <ATLAS_EV_DIR>/PT-FUNC-01X_01_*.txt y resultados_ers2.json.  Solo entorno local, datos ficticios.
"""
import asyncio
import base64
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EV_REL = os.environ.get('ATLAS_EV_DIR', '02-EP3_Informe/Evidencias/ejecucion').replace('\\', '/')
EV = REPO / EV_REL
EV.mkdir(parents=True, exist_ok=True)
API = os.environ.get('API', 'http://localhost:4450')
LOGIN = os.environ.get('RUTA_LOGIN', '/autenticacion/login')
USUARIOS = os.environ.get('RUTA_USUARIOS', '/usuarios')
CLIENTES = os.environ.get('RUTA_CLIENTES', '/clientes')
CONTRATOS = os.environ.get('RUTA_CONTRATOS', '/contratos')
ADMIN = (os.environ.get('ADMIN_USER', 'admin'), os.environ.get('ADMIN_PASS', 'admin'))
SUF = datetime.datetime.now().strftime('%H%M%S')
RESULTS = {}


def _bash():
    for c in (os.environ.get('BASH_EXE'), r'C:\Program Files\Git\bin\bash.exe', shutil.which('bash')):
        if c and os.path.exists(c) and 'system32' not in c.lower():
            return c
    return 'bash'


def db(sql):
    r = subprocess.run([_bash(), '-c', f'docker exec atlas-postgres psql -U postgres -d atlas -At -F "|" -c "{sql}"'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    return (r.stdout + r.stderr).strip()


def http(method, path, body=None, token=None, raw=None, ctype=None):
    h = {}
    data = None
    if raw is not None:
        data, h['Content-Type'] = raw, ctype
    elif body is not None:
        data, h['Content-Type'] = json.dumps(body).encode(), 'application/json'
    if token:
        h['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(API + path, data=data, method=method, headers=h)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read().decode(errors='replace'), (time.time() - t0) * 1000
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors='replace'), (time.time() - t0) * 1000
    except Exception as e:  # noqa
        return 0, str(e), (time.time() - t0) * 1000


def limpio(s):
    """Quita tokens JWT de lo que se registra como evidencia."""
    return re.sub(r'eyJ[\w-]+\.[\w-]+\.[\w-]+', '<JWT redactado>', str(s))


def token(user, pwd):
    st, b, _ = http('POST', LOGIN, {'nombre_usuario': user, 'password': pwd})
    return json.loads(b).get('token') if st == 200 else None


def multipart(campos, archivos):
    """archivos: lista de (campo, nombre, tipo, contenido); permite repetir el mismo campo."""
    bd = '----atlasers2' + uuid.uuid4().hex
    out = b''
    for k, v in campos.items():
        out += f'--{bd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for campo, fn, ct, contenido in archivos:
        out += f'--{bd}\r\nContent-Disposition: form-data; name="{campo}"; filename="{fn}"\r\nContent-Type: {ct}\r\n\r\n'.encode() + contenido + b'\r\n'
    return out + f'--{bd}--\r\n'.encode(), f'multipart/form-data; boundary={bd}'


class Case:
    def __init__(self, cid, titulo, req, tipo, slug):
        self.cid, self.titulo, self.req, self.tipo, self.slug = cid, titulo, req, tipo, slug
        self.lines, self.crit, self.t0 = [], [], datetime.datetime.now()

    def log(self, s=''):
        self.lines.append(s)

    def chk(self, texto, ok, detalle=''):
        self.crit.append((texto, ok, detalle))
        etq = 'NO EVALUADO' if ok is None else ('CUMPLE' if ok else 'NO CUMPLE')
        self.log(f'  [{etq}] {texto}' + (f' — {detalle}' if detalle else ''))

    def done(self):
        ev = [c for c in self.crit if c[1] is not None]
        v = 'Aprobado' if ev and all(c[1] for c in ev) else 'Fallido'
        self.log('')
        self.log(f'VEREDICTO: {v}  ({sum(1 for c in ev if c[1])}/{len(ev)} criterios evaluados cumplidos; {len(self.crit) - len(ev)} no evaluados)')
        head = [f'Caso: {self.cid} — {self.titulo}', f'Requerimiento(s): {self.req}', f'Tipo: {self.tipo}',
                f'Inicio: {self.t0:%Y-%m-%d %H:%M:%S}   Fin: {datetime.datetime.now():%Y-%m-%d %H:%M:%S}',
                f'Entorno: Docker local, API {API}; caso derivado del ERS v2.0 (24-jun-2026)', '']
        fn = EV / f'{self.cid}_01_{self.slug}.txt'
        fn.write_text('\n'.join(head + self.lines) + '\n', encoding='utf-8')
        RESULTS[self.cid] = {'titulo': self.titulo, 'req': self.req, 'tipo': self.tipo, 'veredicto': v,
                             'criterios': [{'texto': t, 'cumple': o, 'detalle': d} for t, o, d in self.crit],
                             'evidencia': f'{EV_REL}/{fn.name}', 'fecha': self.t0.strftime('%Y-%m-%d %H:%M')}
        print(f'{self.cid:12s} {v}')


def func012():
    L = Case('PT-FUNC-012', 'Bloqueo temporal tras 5 intentos fallidos de inicio de sesión', 'RF-1.3 (ERS v2.0)', 'Funcional / seguridad', 'bloqueo_intentos')
    usr, ok_pwd = f'lock_{SUF}', 'Bloqueo#Prueba-2026'
    st, b, _ = http('POST', USUARIOS, {'nombre_usuario': usr, 'contrasena_hash': ok_pwd, 'correo': f'lock_{SUF}@atlasfake.com'})
    L.log(f'1) Se registra el usuario ficticio {usr} -> HTTP {st}')
    L.chk('El usuario de prueba se crea correctamente', st in (200, 201), f'HTTP {st}')
    codigos = []
    L.log('2) Cinco inicios de sesión con contraseña incorrecta')
    for i in range(1, 6):
        s, body, ms = http('POST', LOGIN, {'nombre_usuario': usr, 'password': f'incorrecta{i}'})
        codigos.append(s)
        L.log(f'   intento {i}: HTTP {s} ({ms:.0f} ms) {limpio(body)[:70]}')
    L.chk('Los 5 intentos incorrectos son rechazados (401)', codigos == [401] * 5, f'códigos: {codigos}')
    s6, body6, ms6 = http('POST', LOGIN, {'nombre_usuario': usr, 'password': ok_pwd})
    L.log(f'3) Sexto intento con la contraseña CORRECTA -> HTTP {s6}: {limpio(body6)[:140]}')
    bloqueado = s6 != 200 and (s6 in (423, 429, 403) or 'bloque' in body6.lower())
    L.chk('Con la cuenta bloqueada, la contraseña correcta no inicia sesión (no devuelve 200)', s6 != 200, f'HTTP {s6}')
    L.chk('La respuesta indica el bloqueo (423, 429 o 403, o un mensaje de bloqueo)', bloqueado, f'HTTP {s6}')
    L.chk('El mensaje informa el tiempo de bloqueo (15 minutos)', bloqueado and '15' in body6, limpio(body6)[:100] or 'sin cuerpo')
    ta = token(*ADMIN)
    L.log(f'4) El bloqueo no debe afectar a otros usuarios: inicio de sesión de {ADMIN[0]} -> {"200" if ta else "falló"}')
    L.chk('El bloqueo de un usuario no afecta a los demás', ta is not None)
    L.chk('La cuenta se desbloquea a los 15 minutos', None, 'requiere esperar 15 minutos; se verifica aparte con un reloj o con la configuración del tiempo de bloqueo')
    L.log('5) Limpieza: ' + db(f"delete from usuarios where nombre_usuario='{usr}'"))
    L.done()


def func013():
    L = Case('PT-FUNC-013', 'Múltiples documentos por contrato', 'RF-5.2 (ERS v2.0)', 'Funcional', 'multiples_documentos')
    ta = token(*ADMIN)
    st, b, _ = http('POST', CLIENTES, {'nombre': f'Cliente docs {SUF}', 'correo': f'docs_{SUF}@atlasfake.com'}, ta)
    cid = json.loads(b).get('id') if st in (200, 201) else None
    L.log(f'1) Cliente de prueba -> HTTP {st}, id {cid}')
    campos = {'cliente_id': cid, 'titulo': f'Contrato multi {SUF}', 'descripcion': 'prueba RF-5.2', 'fecha_inicio': '2026-01-01', 'fecha_fin': '2026-12-31'}
    pdf = b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'
    resultados = {}
    for campo in ('file', 'files', 'documentos'):
        raw, ct = multipart(dict(campos, titulo=f'{campos["titulo"]}-{campo}'), [(campo, 'a.pdf', 'application/pdf', pdf + b'A'), (campo, 'b.pdf', 'application/pdf', pdf + b'B')])
        s, body, _ = http('POST', CONTRATOS, raw=raw, ctype=ct, token=ta)
        kid = json.loads(body).get('id') if s in (200, 201) and body.startswith('{') else None
        n = db(f'select count(*) from documentos_contrato where contract_id={kid}') if kid else '-'
        resultados[campo] = (s, kid, n)
        L.log(f'2) POST {CONTRATOS} con dos archivos en el campo «{campo}» -> HTTP {s}, contrato {kid}, documentos guardados: {n}')
    mejor = max((int(v[2]) if str(v[2]).isdigit() else 0) for v in resultados.values())
    L.chk('La creación del contrato con dos archivos es aceptada (201)', any(v[0] == 201 for v in resultados.values()), 'códigos: ' + ', '.join(f'{k}={v[0]}' for k, v in resultados.items()))
    L.chk('Quedan 2 documentos asociados al mismo contrato', mejor >= 2, f'máximo de documentos guardados en un contrato: {mejor}')
    L.chk('Cada documento es descargable por separado', None, 'no evaluado: depende del endpoint de descarga del sistema evaluado')
    L.done()


def _buscar(env, candidatos, nombres):
    for c in [os.environ.get(env)] + candidatos:
        if c and Path(c).exists():
            return str(c)
    for n in nombres:
        r = shutil.which(n)
        if r:
            return r
    return None


async def _usab004_medir():
    """Abre Chrome headless, completa formularios con datos inválidos y mide qué muestra la interfaz y qué se envía."""
    import websockets
    web = os.environ.get('WEB', 'http://localhost:3350')
    chrome_exe = _buscar('CHROME_EXE', [r'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'], ['google-chrome', 'chromium', 'chrome'])
    if not chrome_exe:
        raise RuntimeError('No se encontró Chrome (defina CHROME_EXE)')
    perfil = tempfile.mkdtemp(prefix='atlas-ers2-')
    proc = subprocess.Popen([chrome_exe, '--headless=new', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=9445', f'--user-data-dir={perfil}', 'about:blank'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(30):
            time.sleep(1)
            try:
                tabs = json.load(urllib.request.urlopen('http://localhost:9445/json'))
                ws_url = [x for x in tabs if x['type'] == 'page'][0]['webSocketDebuggerUrl']
                break
            except Exception:  # noqa
                continue
        if not ws_url:
            raise RuntimeError('Chrome no abrió el puerto de depuración')
        ta = token(*ADMIN)
        payload = json.loads(base64.urlsafe_b64decode(ta.split('.')[1] + '=' * (-len(ta.split('.')[1]) % 4)))
        usuario = json.dumps(json.dumps({'nombre_usuario': ADMIN[0], **payload}))
        out = {}
        async with websockets.connect(ws_url, max_size=None) as ws:
            n = 0
            eventos = []

            async def call(method, **params):
                nonlocal n
                n += 1
                i = n
                await ws.send(json.dumps({'id': i, 'method': method, 'params': params}))
                while True:
                    m = json.loads(await ws.recv())
                    if m.get('id') == i:
                        return m.get('result', m)
                    if m.get('method') == 'Network.requestWillBeSent':
                        eventos.append(m['params']['request'])

            async def ev(expr):
                r = await call('Runtime.evaluate', expression=expr, awaitPromise=True, returnByValue=True)
                return r.get('result', {}).get('value')

            async def esperar(seg):
                fin = time.time() + seg
                while time.time() < fin:
                    try:
                        m = json.loads(await asyncio.wait_for(ws.recv(), timeout=0.3))
                        if m.get('method') == 'Network.requestWillBeSent':
                            eventos.append(m['params']['request'])
                    except asyncio.TimeoutError:
                        pass

            async def ir(ruta, sesion):
                await call('Page.navigate', url=web + '/login')
                await esperar(2)
                if sesion:
                    await ev(f"localStorage.setItem('token','{ta}');localStorage.setItem('user',{usuario});localStorage.setItem('role','administrador');true")
                else:
                    await ev("localStorage.removeItem('token');localStorage.removeItem('user');true")
                await call('Page.navigate', url=web + ruta)
                await esperar(4)

            LLENAR = """((sel, val) => { const e = document.querySelector(sel); if (!e) return false;
                const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
                set.call(e, val); e.dispatchEvent(new Event('input', {bubbles: true})); e.dispatchEvent(new Event('change', {bubbles: true})); return true; })"""
            MEDIR = """(() => ({
                errores_campo: document.querySelectorAll('.Mui-error, [aria-invalid="true"]').length,
                ayudas_visibles: [...document.querySelectorAll('.MuiFormHelperText-root, [role="alert"], .text-red-500, .text-red-600, .error')].filter(e => e.textContent.trim().length > 0).length,
                aviso_general: /completa los campos|obligatorio|inv[aá]lid|requerid/i.test(document.body.innerText),
                invalidos_nativos: document.querySelectorAll(':invalid').length,
                mensaje_nativo: (document.querySelector('input:invalid') || {}).validationMessage || '',
                avanza_paso2: !!document.querySelector('input[name=calle], input[name=comuna]')
            }))()"""
            await call('Page.enable')
            await call('Runtime.enable')
            await call('Network.enable')

            def posts():
                return [r for r in eventos if r.get('method') == 'POST' and ':4450' in r.get('url', '')]

            # --- Registro: correo inválido y contraseña débil
            await ir('/registro', False)
            eventos.clear()
            await ev(LLENAR + "('input[name=nombre_usuario]','ux')")
            await ev(LLENAR + "('input[name=correo]','correo-sin-arroba')")
            await ev(LLENAR + "('input[name=contrasena_hash]','abc')")
            await ev("(document.querySelector('button[type=submit]')||{click(){}}).click()")
            await esperar(2.5)
            out['registro_correo_invalido'] = {**(await ev(MEDIR)), 'solicitudes_post': len(posts())}
            eventos.clear()
            await ev(LLENAR + "('input[name=correo]','ux_ers2@atlasfake.com')")
            await ev("(document.querySelector('button[type=submit]')||{click(){}}).click()")
            await esperar(3)
            out['registro_password_debil'] = {**(await ev(MEDIR)), 'solicitudes_post': len(posts())}
            # --- Cliente: nombre vacío y correo inválido
            await ir('/clientes/nuevo', True)
            eventos.clear()
            await ev("([...document.querySelectorAll('button')].find(b => /Crear Cliente/i.test(b.textContent))||{click(){}}).click()")
            await esperar(2)
            out['cliente_campos_vacios'] = {**(await ev(MEDIR)), 'solicitudes_post': len(posts())}
            eventos.clear()
            await ev(LLENAR + "('input[data-testid=input-cliente-nombre]','Cliente UI ERS2')")
            await ev("(() => { const c = document.querySelector('input[type=email]'); if (!c) return false; const s = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; s.call(c, 'sin-arroba'); c.dispatchEvent(new Event('input', {bubbles: true})); return true; })()")
            await ev("([...document.querySelectorAll('button')].find(b => /Crear Cliente/i.test(b.textContent))||{click(){}}).click()")
            await esperar(3)
            out['cliente_correo_invalido'] = {**(await ev(MEDIR)), 'solicitudes_post': len(posts())}
        return out
    finally:
        proc.terminate()
        shutil.rmtree(perfil, ignore_errors=True)
        db("delete from usuarios where nombre_usuario='ux' or correo='ux_ers2@atlasfake.com'")
        db("delete from clientes where nombre='Cliente UI ERS2'")


def usab004():
    L = Case('PT-USAB-004', 'Validaciones directas en los campos', 'NFR-USAB-4 (ERS v2.0)', 'Usabilidad', 'validaciones_campos')
    m = asyncio.run(_usab004_medir())
    for k, v in m.items():
        L.log(f'{k}: ' + json.dumps(v, ensure_ascii=False))
    reg, deb, vac, cor = m['registro_correo_invalido'], m['registro_password_debil'], m['cliente_campos_vacios'], m['cliente_correo_invalido']
    con_mensaje = lambda x: (x['errores_campo'] + x['ayudas_visibles']) > 0
    L.chk('Registro: el correo inválido muestra un mensaje de error asociado al campo', con_mensaje(reg), f"errores de campo {reg['errores_campo']}, ayudas visibles {reg['ayudas_visibles']}, mensaje nativo del navegador: «{reg['mensaje_nativo']}»")
    L.chk('Registro: el formulario no se envía con un correo inválido', reg['solicitudes_post'] == 0, f"solicitudes POST: {reg['solicitudes_post']}")
    L.chk('Registro: una contraseña débil («abc») se advierte antes de avanzar, sin esperar al servidor', (not deb['avanza_paso2']) or con_mensaje(deb), f"avanza al paso 2 de la empresa: {deb['avanza_paso2']}; mensajes en pantalla: {deb['errores_campo'] + deb['ayudas_visibles']}")
    L.chk('Cliente: un campo obligatorio vacío muestra un mensaje junto al campo (no solo un aviso general)', con_mensaje(vac), f"errores de campo {vac['errores_campo']}, ayudas visibles {vac['ayudas_visibles']}, aviso general: {vac['aviso_general']}")
    L.chk('Cliente: un correo inválido no se envía', cor['solicitudes_post'] == 0 or con_mensaje(cor), f"solicitudes POST: {cor['solicitudes_post']}; mensajes en pantalla: {cor['errores_campo'] + cor['ayudas_visibles']}")
    L.chk('Los campos inválidos se marcan con aria-invalid', any(x['errores_campo'] > 0 for x in (reg, deb, vac, cor)), f"campos marcados: {[x['errores_campo'] for x in (reg, deb, vac, cor)]}")
    L.chk('Una fecha de término anterior a la de inicio se rechaza en el formulario de contrato', None, 'no automatizado en esta ejecución (requiere seleccionar cliente en el formulario)')
    L.done()


if __name__ == '__main__':
    sel = sys.argv[1:]
    _prev = EV / 'resultados_ers2.json'
    if sel and _prev.exists():
        RESULTS.update(json.loads(_prev.read_text(encoding='utf-8')))
    for f in (func012, func013, usab004):
        if sel and f.__name__ not in sel:
            continue
        try:
            f()
        except Exception as e:  # noqa
            print('ERROR en', f.__name__, repr(e))
            RESULTS[f.__name__] = {'veredicto': 'Bloqueado', 'error': repr(e)}
    (EV / 'resultados_ers2.json').write_text(json.dumps(RESULTS, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Resultados en', EV / 'resultados_ers2.json')
