from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import uuid
from datetime import datetime

app = Flask(__name__, static_folder='static/static')
app.secret_key = 'sigpqr_clave_secreta_2024'

# ================================================================
#  ESTRUCTURAS DE DATOS NO LINEALES  ─  PILAS Y COLAS
# ================================================================

class Nodo:
    """
    Nodo genérico para Pila y Cola.
    Atributos:
        dato      : información almacenada
        siguiente : puntero al siguiente nodo
    """
    def __init__(self, dato):
        self.dato      = dato
        self.siguiente = None


class Pila:
    """
    PILA (Stack) — LIFO (Last In, First Out)
    ─────────────────────────────────────────
    Uso en SIGPQR:
      Cada PQR posee su propia Pila de historial de estados.
      Cada vez que el estado cambia se APILA un nuevo registro.
      La CIMA siempre contiene el estado más reciente.

    Complejidades:
      apilar()    O(1)
      desapilar() O(1)
      ver_cima()  O(1)
      a_lista()   O(n)
    """
    def __init__(self):
        self.cima    = None
        self.tamanio = 0

    def esta_vacia(self):
        return self.cima is None

    def apilar(self, dato):
        """Inserta dato en la cima. O(1)."""
        nuevo           = Nodo(dato)
        nuevo.siguiente = self.cima
        self.cima       = nuevo
        self.tamanio   += 1

    def desapilar(self):
        """Elimina y retorna el dato de la cima. O(1)."""
        if self.esta_vacia():
            return None                    # si no hay pqr no puedes quitar nada
        dato          = self.cima.dato      # guardas lo que tiene el plato de arriba
        self.cima     = self.cima.siguiente 
        self.tamanio -= 1
        return dato

    def ver_cima(self):
        """Consulta sin eliminar. O(1)."""
        return None if self.esta_vacia() else self.cima.dato

    def a_lista(self):
        """Retorna todos los elementos de cima → base. O(n)."""
        resultado = []
        actual    = self.cima
        while actual:
            resultado.append(actual.dato)
            actual = actual.siguiente
        return resultado


class Cola:
    """
    COLA (Queue) — FIFO (First In, First Out)
    ──────────────────────────────────────────
    Uso en SIGPQR:
      Al radicar una PQR se ENCOLA en la cola de atención.
      El funcionario siempre atiende el FRENTE (la más antigua).
      Garantiza equidad: primero en llegar, primero en ser atendido.

    Complejidades:
      encolar()    O(1)
      desencolar() O(1)
      ver_frente() O(1)
      a_lista()    O(n)
    """
    def __init__(self):
        self.frente  = None
        self.final   = None
        self.tamanio = 0

    def esta_vacia(self):
        return self.frente is None

    def encolar(self, dato):
        """Agrega dato al final. O(1)."""
        nuevo = Nodo(dato)
        if self.esta_vacia():
            self.frente = self.final = nuevo
        else:
            self.final.siguiente = nuevo
            self.final           = nuevo
        self.tamanio += 1

    def desencolar(self):
        """Elimina y retorna el dato del frente. O(1)."""
        if self.esta_vacia():
            return None
        dato        = self.frente.dato
        self.frente = self.frente.siguiente
        if self.frente is None:
            self.final = None
        self.tamanio -= 1
        return dato

    def ver_frente(self):
        """Consulta sin eliminar. O(1)."""
        return None if self.esta_vacia() else self.frente.dato

    def a_lista(self):
        """Retorna todos los elementos de frente → final. O(n)."""
        resultado = []
        actual    = self.frente
        while actual:
            resultado.append(actual.dato)
            actual = actual.siguiente
        return resultado


# ================================================================
#  ALMACENAMIENTO EN MEMORIA  (prototipo académico)
# ================================================================

cola_pqr_pendientes = Cola()   # Cola FIFO: PQRs esperando atención
pqrs_registradas    = {}       # id → dict  (incluye pila de historial)
usuarios            = {
    'admin@sigpqr.gov': {
        'password': 'admin123',
        'nombre'  : 'Administrador',
        'rol'     : 'admin',
    }
}


# ─────────────────────── Utilidades ────────────────────────────

def generar_id():
    return 'PQR-' + uuid.uuid4().hex[:8].upper()


def calcular_estadisticas():
    total      = len(pqrs_registradas)
    pendientes = sum(1 for p in pqrs_registradas.values() if p['estado'] == 'Pendiente')
    en_proceso = sum(1 for p in pqrs_registradas.values() if p['estado'] == 'En Proceso')
    resueltas  = sum(1 for p in pqrs_registradas.values() if p['estado'] == 'Resuelto')
    vencidas   = sum(1 for p in pqrs_registradas.values() if p.get('vencida', False))
    return {
        'total'     : total,
        'pendientes': pendientes,
        'en_proceso': en_proceso,
        'resueltas' : resueltas,
        'vencidas'  : vencidas,
    }


def cargar_datos_demo():
    """
    Carga 6 PQRs de ejemplo para que el prototipo luzca poblado.
    Demuestra el uso de Pila (historial por PQR) y Cola (pendientes).
    """
    demos = [
        ('Petición',   'Servicios Públicos', 'Alta',  'admin@sigpqr.gov',
         'Solicito revisión urgente del medidor de agua sector norte.',
         '2024-11-01 08:00', 'En Proceso', False),
        ('Queja',      'Infraestructura',    'Media', 'ciudadano1@mail.com',
         'Hueco en carrera 45 lleva 3 meses sin reparar.',
         '2024-11-02 09:30', 'Pendiente', False),
        ('Reclamo',    'Transporte',         'Alta',  'ciudadano2@mail.com',
         'Ruta 23 no pasa desde hace 2 días consecutivos.',
         '2024-11-03 11:00', 'En Proceso', False),
        ('Sugerencia', 'Medio Ambiente',     'Baja',  'ciudadano3@mail.com',
         'Instalar más puntos de reciclaje en los parques del municipio.',
         '2024-11-04 14:20', 'Resuelto', False),
        ('Petición',   'Seguridad',          'Alta',  'ciudadano4@mail.com',
         'Solicitar patrullaje nocturno en el barrio La Esperanza.',
         '2024-11-05 16:00', 'Pendiente', True),
        ('Queja',      'Educación',          'Media', 'ciudadano5@mail.com',
         'Falta de materiales didácticos en escuela pública sector 2.',
         '2024-11-06 10:45', 'Resuelto', False),
    ]

    for tipo, cat, urg, usuario, desc, fecha, estado, vencida in demos:
        pqr_id    = generar_id()
        historial = Pila()

        # Siempre se apila el estado inicial
        historial.apilar({'estado': 'Radicado', 'fecha': fecha,
                          'descripcion': 'PQR radicada en el sistema SIGPQR'})

        if estado in ('En Proceso', 'Resuelto'):
            historial.apilar({'estado': 'En Proceso', 'fecha': '2024-11-07 10:00',
                              'descripcion': 'Desencolada y asignada a funcionario'})
        if estado == 'Resuelto':
            historial.apilar({'estado': 'Resuelto', 'fecha': '2024-11-08 14:00',
                              'descripcion': 'PQR atendida y cerrada satisfactoriamente'})

        pqr = {
            'id'             : pqr_id,
            'tipo'           : tipo,
            'categoria'      : cat,
            'urgencia'       : urg,
            'descripcion'    : desc,
            'fecha'          : fecha,
            'estado'         : estado,
            'usuario'        : usuario,
            'vencida'        : vencida,
            'pila_historial' : historial,
        }
        pqrs_registradas[pqr_id] = pqr
        if estado == 'Pendiente':
            cola_pqr_pendientes.encolar(pqr_id)


cargar_datos_demo()


# ================================================================
#  RUTAS
# ================================================================

@app.route('/')
def index():
    ultimas = list(pqrs_registradas.values())[-3:]
    return render_template('index.html', ultimas=ultimas, stats=calcular_estadisticas())


# ─────────── Autenticación ──────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        usuario  = usuarios.get(email)
        if usuario and usuario['password'] == password:
            session['usuario'] = email
            session['nombre']  = usuario['nombre']
            session['rol']     = usuario['rol']
            flash('¡Bienvenido de nuevo, ' + usuario['nombre'] + '!', 'success')
            return redirect(url_for('dashboard'))
        flash('Correo o contraseña incorrectos.', 'error')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        nombre   = request.form.get('nombre', '').strip()
        password = request.form.get('password', '')
        if email in usuarios:
            flash('Ese correo ya está registrado.', 'error')
        else:
            usuarios[email] = {'password': password, 'nombre': nombre, 'rol': 'ciudadano'}
            session['usuario'] = email
            session['nombre']  = nombre
            session['rol']     = 'ciudadano'
            flash('¡Cuenta creada exitosamente!', 'success')
            return redirect(url_for('dashboard'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada correctamente.', 'info')
    return redirect(url_for('index'))


# ─────────── PQR ───────────────────────────────────────────────

@app.route('/submit-pqr', methods=['GET', 'POST'])
def submit_pqr():
    if request.method == 'POST':
        pqr_id    = generar_id()
        historial = Pila()

        # Se APILA el primer estado
        historial.apilar({
            'estado'      : 'Radicado',
            'fecha'       : datetime.now().strftime('%Y-%m-%d %H:%M'),
            'descripcion' : 'PQR radicada exitosamente en SIGPQR',
        })

        pqr = {
            'id'             : pqr_id,
            'tipo'           : request.form.get('tipo',        'Petición'),
            'categoria'      : request.form.get('categoria',   'General'),
            'urgencia'       : request.form.get('urgencia',    'Media'),
            'descripcion'    : request.form.get('descripcion', ''),
            'fecha'          : datetime.now().strftime('%Y-%m-%d %H:%M'),
            'estado'         : 'Pendiente',
            'usuario'        : session.get('usuario', 'anónimo'),
            'vencida'        : False,
            'pila_historial' : historial,
        }

        pqrs_registradas[pqr_id] = pqr
        cola_pqr_pendientes.encolar(pqr_id)    # Se ENCOLA en la cola FIFO

        flash('PQR radicada con éxito. Número: ' + pqr_id, 'success')
        return redirect(url_for('tracking', pqr_id=pqr_id))

    return render_template('submit_pqr.html')


@app.route('/tracking')
def tracking():
    pqr_id    = request.args.get('pqr_id', '').strip().upper()
    pqr       = pqrs_registradas.get(pqr_id)
    historial = pqr['pila_historial'].a_lista() if pqr else []
    return render_template('tracking.html', pqr=pqr, historial=historial, pqr_id=pqr_id)


@app.route('/dashboard')
def dashboard():
    if 'usuario' not in session:
        flash('Debes iniciar sesión para acceder al panel.', 'error')
        return redirect(url_for('login'))

    cola_ids    = cola_pqr_pendientes.a_lista()
    cola_actual = [pqrs_registradas[i] for i in cola_ids if i in pqrs_registradas]
    todas_pqrs  = list(pqrs_registradas.values())
    fecha_hoy   = datetime.now().strftime('%d/%m/%Y')

    return render_template(
        'dashboard.html',
        pqrs      = todas_pqrs,
        cola      = cola_actual,
        stats     = calcular_estadisticas(),
        usuario   = session.get('nombre'),
        rol       = session.get('rol'),
        fecha_hoy = fecha_hoy,
    )


# ─────────── API REST ──────────────────────────────────────────

@app.route('/api/procesar-siguiente', methods=['POST'])
def procesar_siguiente():
    if 'usuario' not in session:
        return jsonify({'error': 'No autorizado'}), 401

    pqr_id = cola_pqr_pendientes.desencolar()     # DESENCOLA del frente (FIFO)
    if pqr_id and pqr_id in pqrs_registradas:
        pqr           = pqrs_registradas[pqr_id]
        pqr['estado'] = 'En Proceso'
        pqr['pila_historial'].apilar({             # APILA nuevo estado
            'estado'      : 'En Proceso',
            'fecha'       : datetime.now().strftime('%Y-%m-%d %H:%M'),
            'descripcion' : 'Desencolada — asignada a funcionario',
        })
        return jsonify({'success': True, 'pqr_id': pqr_id, 'stats': calcular_estadisticas()})
    return jsonify({'success': False, 'message': 'La cola está vacía'})


@app.route('/api/resolver/<pqr_id>', methods=['POST'])
def resolver_pqr(pqr_id):
    if 'usuario' not in session:
        return jsonify({'error': 'No autorizado'}), 401

    pqr = pqrs_registradas.get(pqr_id.upper())
    if pqr:
        pqr['estado'] = 'Resuelto'
        pqr['pila_historial'].apilar({             # APILA estado Resuelto
            'estado'      : 'Resuelto',
            'fecha'       : datetime.now().strftime('%Y-%m-%d %H:%M'),
            'descripcion' : 'Resuelta por ' + session.get('nombre', '—'),
        })
        return jsonify({'success': True, 'stats': calcular_estadisticas()})
    return jsonify({'success': False})


@app.route('/api/buscar-pqr', methods=['POST'])
def buscar_pqr_api():
    data   = request.get_json() or {}
    pqr_id = data.get('id', '').strip().upper()
    pqr    = pqrs_registradas.get(pqr_id)
    if pqr:
        return jsonify({
            'found'    : True,
            'id'       : pqr['id'],
            'tipo'     : pqr['tipo'],
            'estado'   : pqr['estado'],
            'fecha'    : pqr['fecha'],
            'categoria': pqr['categoria'],
            'urgencia' : pqr['urgencia'],
        })
    return jsonify({'found': False})


if __name__ == '__main__':
    app.run(debug=True, port=5000)