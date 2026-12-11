#!/usr/bin/env python3
"""Casos de prueba para los cambios del ERS v2.0 de Atlas (24-jun-2026).

  PT-FUNC-012  RF-1.3  Bloqueo temporal tras 5 intentos fallidos de inicio de sesión (15 minutos)
  PT-FUNC-013  RF-5.2  Múltiples documentos por contrato

Están pensados para ejecutarse sobre el código del ET (CodigoFuenteETA). Si el sistema evaluado no implementa el
requerimiento, el caso resulta Fallido: eso es un hallazgo, no un error del script. La ruta de los endpoints puede variar en
otra versión: se configuran con las variables API, RUTA_LOGIN, RUTA_USUARIOS, RUTA_CLIENTES y RUTA_CONTRATOS.

Salida: <ATLAS_EV_DIR>/PT-FUNC-01X_01_*.txt y resultados_ers2.json.  Solo entorno local, datos ficticios.
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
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


if __name__ == '__main__':
    sel = sys.argv[1:]
    for f in (func012, func013):
        if sel and f.__name__ not in sel:
            continue
        try:
            f()
        except Exception as e:  # noqa
            print('ERROR en', f.__name__, repr(e))
            RESULTS[f.__name__] = {'veredicto': 'Bloqueado', 'error': repr(e)}
    (EV / 'resultados_ers2.json').write_text(json.dumps(RESULTS, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Resultados en', EV / 'resultados_ers2.json')
