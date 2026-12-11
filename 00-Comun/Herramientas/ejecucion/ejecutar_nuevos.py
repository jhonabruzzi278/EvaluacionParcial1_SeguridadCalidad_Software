#!/usr/bin/env python3
"""Casos nuevos de la iteración ET: verifican controles que NO existían en la versión evaluada en EP3.

  PT-NEW-001  Migración de contraseñas legadas a bcrypt al arrancar (corrección de INC-02)
  PT-NEW-002  El backend no arranca sin un JWT_SECRET robusto (corrección de INC-04)
  PT-NEW-003  Los contenedores no se ejecutan como root (endurecimiento de imágenes)

Requiere Atlas levantado (contenedores atlas-backend, atlas-frontend y atlas-postgres) y Docker.
Salida: <ATLAS_EV_DIR>/PT-NEW-00X_01_*.txt y resultados_nuevos.json (no se mezclan con los 30 casos del plan base).
Solo actúa sobre el entorno local, con datos ficticios (se crea y se elimina un usuario de prueba).
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
EV_REL = os.environ.get('ATLAS_EV_DIR', '02-EP3_Informe/Evidencias/ejecucion').replace('\\', '/')
EV = REPO / EV_REL
EV.mkdir(parents=True, exist_ok=True)
API = os.environ.get('API', 'http://localhost:4450')
IMAGEN = os.environ.get('ATLAS_BACKEND_IMAGE', 'codigofuentea-atlas-backend')
RESULTS = {}


def _bash():
    for c in (os.environ.get('BASH_EXE'), r'C:\Program Files\Git\bin\bash.exe', shutil.which('bash')):
        if c and os.path.exists(c) and 'system32' not in c.lower():
            return c
    return 'bash'


def sh(cmd, timeout=120):
    r = subprocess.run([_bash(), '-c', cmd], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


def db(sql):
    return sh(f'docker exec atlas-postgres psql -U postgres -d atlas -At -F "|" -c "{sql}"')[1]


def http(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
    except Exception as e:  # noqa
        return 0, str(e)


def esperar_api(max_s=60):
    t0 = time.time()
    while time.time() - t0 < max_s:
        if http('GET', '/')[0] == 200:
            return True
        time.sleep(2)
    return False


class Case:
    def __init__(self, cid, titulo, req, tipo, slug):
        self.cid, self.titulo, self.req, self.tipo, self.slug = cid, titulo, req, tipo, slug
        self.lines, self.crit, self.t0 = [], [], datetime.datetime.now()

    def log(self, s=''):
        self.lines.append(s)

    def chk(self, texto, ok, detalle=''):
        self.crit.append((texto, ok, detalle))
        self.log(f'  [{"CUMPLE" if ok else "NO CUMPLE"}] {texto}' + (f' — {detalle}' if detalle else ''))

    def done(self):
        ok = all(c[1] for c in self.crit)
        v = 'Aprobado' if ok else 'Fallido'
        self.log('')
        self.log(f'VEREDICTO: {v}  ({sum(1 for c in self.crit if c[1])}/{len(self.crit)} criterios cumplidos)')
        head = [f'Caso: {self.cid} — {self.titulo}', f'Requerimiento(s): {self.req}', f'Tipo: {self.tipo}',
                f'Inicio: {self.t0:%Y-%m-%d %H:%M:%S}   Fin: {datetime.datetime.now():%Y-%m-%d %H:%M:%S}',
                'Entorno: Docker local (atlas-backend/atlas-frontend/atlas-postgres), datos ficticios', '']
        fn = EV / f'{self.cid}_01_{self.slug}.txt'
        fn.write_text('\n'.join(head + self.lines) + '\n', encoding='utf-8')
        RESULTS[self.cid] = {'titulo': self.titulo, 'req': self.req, 'tipo': self.tipo, 'veredicto': v,
                             'criterios': [{'texto': t, 'cumple': o, 'detalle': d} for t, o, d in self.crit],
                             'evidencia': f'{EV_REL}/{fn.name}', 'fecha': self.t0.strftime('%Y-%m-%d %H:%M')}
        print(f'{self.cid:12s} {v}')


# --------------------------------------------------------------------------- PT-NEW-001
def new001():
    L = Case('PT-NEW-001', 'Migración de contraseñas legadas a bcrypt al arrancar', 'NFR-SEG-2; corrección de INC-02', 'Seguridad (regresión / migración)', 'migracion_contrasenas')
    clave = 'Legado#Plano-2026'
    db("delete from usuarios where nombre_usuario='mig_test'")
    admin_antes = db("select contrasena_hash from usuarios where nombre_usuario='admin'")
    L.log("1) Se inserta un usuario ficticio con la contraseña en texto plano (estado de las bases anteriores a la corrección)")
    L.log('   ' + db(f"insert into usuarios(nombre_usuario, contrasena_hash, correo) values ('mig_test','{clave}','mig@atlasfake.com') returning id"))
    L.log('   contrasena_hash antes del reinicio: ' + db("select contrasena_hash from usuarios where nombre_usuario='mig_test'"))
    L.log('2) Se reinicia el backend (docker restart atlas-backend) y se espera a que responda')
    sh('docker restart atlas-backend')
    arriba = esperar_api()
    L.log(f'   API disponible tras el reinicio: {arriba}')
    despues = db("select contrasena_hash from usuarios where nombre_usuario='mig_test'")
    admin_despues = db("select contrasena_hash from usuarios where nombre_usuario='admin'")
    logs = sh('docker logs --tail 30 atlas-backend 2>&1 | grep -i migrad')[1]
    L.log('3) contrasena_hash después del reinicio: ' + despues[:20] + '… (' + str(len(despues)) + ' caracteres)')
    L.log('   Registro del backend: ' + (logs or '(sin línea de migración)'))
    L.chk('El backend vuelve a estar disponible tras el reinicio', arriba)
    L.chk('La contraseña en texto plano se convierte en un hash bcrypt ($2a$/$2b$/$2y$)', despues.startswith(('$2a$', '$2b$', '$2y$')), f'prefijo: {despues[:4]}')
    L.chk('La migración es idempotente: el hash ya existente del administrador no cambia', admin_antes == admin_despues and admin_despues.startswith('$2'), 'hash del administrador idéntico antes y después')
    st, _ = http('POST', '/autenticacion/login', {'nombre_usuario': 'mig_test', 'password': clave})
    L.log(f'4) Inicio de sesión con la contraseña original tras la migración -> HTTP {st}')
    L.chk('El usuario migrado inicia sesión con su contraseña original', st == 200, f'HTTP {st}')
    L.log('5) Limpieza: ' + db("delete from usuarios where nombre_usuario='mig_test'"))
    L.done()


# --------------------------------------------------------------------------- PT-NEW-002
def arrancar(env, nombre):
    sh(f'docker rm -f {nombre}')
    flags = ' '.join(f'-e {k}={v}' for k, v in env.items())
    rc, out = sh(f'docker run -d --name {nombre} -e PORT=4000 -e DATABASE_URL=postgres://u:p@127.0.0.1:5432/x {flags} {IMAGEN}')
    time.sleep(7)
    estado = sh(f"docker inspect -f '{{{{.State.Status}}}} {{{{.State.ExitCode}}}}' {nombre}")[1]
    logs = sh(f'docker logs {nombre} 2>&1 | head -12')[1]
    sh(f'docker rm -f {nombre}')
    return estado, logs


def new002():
    L = Case('PT-NEW-002', 'El backend no arranca sin un JWT_SECRET robusto', 'NFR-SEG-9; corrección de INC-04', 'Seguridad (configuración)', 'jwt_secret_obligatorio')
    escenarios = [('sin JWT_SECRET', {}), ('JWT_SECRET corto («corto»)', {'JWT_SECRET': 'corto'}),
                  ('JWT_SECRET prohibido de 36 caracteres («your-secret-key-change-in-production»)', {'JWT_SECRET': 'your-secret-key-change-in-production'}),
                  ('JWT_SECRET robusto (64 caracteres hexadecimales)', {'JWT_SECRET': 'a1b2c3d4' * 8})]
    res = []
    for i, (nombre, env) in enumerate(escenarios, 1):
        estado, logs = arrancar(env, f'atlas-nuevos-{i}')
        res.append((nombre, estado, logs))
        L.log(f'{i}) Contenedor del backend {nombre}: estado/código de salida = {estado}')
        clave = [l for l in logs.splitlines() if 'JWT_SECRET' in l or 'escuchando' in l or 'Error' in l][:3]
        for l in clave or logs.splitlines()[:3]:
            L.log('     ' + l[:170])
    for nombre, estado, logs in res[:3]:
        L.chk(f'No arranca {nombre}', estado.startswith('exited') and not estado.endswith(' 0') and 'JWT_SECRET' in logs, f'estado: {estado}')
    nombre, estado, logs = res[3]
    L.chk(f'Sí arranca con {nombre}', estado.startswith('running') and 'escuchando' in logs, f'estado: {estado}')
    L.done()


# --------------------------------------------------------------------------- PT-NEW-003
def new003():
    L = Case('PT-NEW-003', 'Los contenedores no se ejecutan como root', 'NFR-SEG-4 (mínimo privilegio); ISO 27001 A.8.2', 'Seguridad (configuración de contenedores)', 'sin_root')
    ub = sh('docker exec atlas-backend id -u')[1]
    uf = sh('docker exec atlas-frontend id -u')[1]
    nb = sh('docker exec atlas-backend id -un')[1]
    nf = sh('docker exec atlas-frontend id -un')[1]
    puertos = sh('docker exec atlas-frontend netstat -tln')[1]
    L.log(f'1) atlas-backend: id -u = {ub} (usuario {nb})')
    L.log(f'2) atlas-frontend: id -u = {uf} (usuario {nf})')
    L.log('3) Puertos en escucha del frontend:\n     ' + puertos.replace('\n', '\n     '))
    L.chk('El backend no se ejecuta como root (uid ≠ 0)', ub.isdigit() and ub != '0', f'uid {ub}')
    L.chk('El frontend (nginx) no se ejecuta como root (uid ≠ 0)', uf.isdigit() and uf != '0', f'uid {uf}')
    L.chk('nginx escucha en un puerto no privilegiado (8080), no en 80', ':8080' in puertos and ':80 ' not in puertos, 'puertos: ' + ' '.join(sorted({p.split()[3] for p in puertos.splitlines() if 'LISTEN' in p})))
    L.done()


if __name__ == '__main__':
    casos = [new001, new002, new003]
    sel = [a for a in sys.argv[1:]]
    for f in casos:
        if sel and f.__name__ not in sel:
            continue
        try:
            f()
        except Exception as e:  # noqa
            print('ERROR en', f.__name__, repr(e))
            RESULTS[f.__name__] = {'veredicto': 'Bloqueado', 'error': repr(e)}
    (EV / 'resultados_nuevos.json').write_text(json.dumps(RESULTS, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Resultados en', EV / 'resultados_nuevos.json')
