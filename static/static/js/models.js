/**
 * ============================================================
 *  SIGPQR — models.js
 *  Espejo en JavaScript de las estructuras de datos implementadas
 *  en Python (manage.py). Úsalas para entender el comportamiento
 *  en el frontend o para explicarle al profesor cómo funcionan.
 * ============================================================
 */

/* ─────────────────────────────────────────────────────────────
   NODO  (Node)
   Elemento básico compartido por Pila y Cola.
───────────────────────────────────────────────────────────── */
class Nodo {
  /**
   * @param {*} dato  - Información almacenada en el nodo
   */
  constructor(dato) {
    this.dato      = dato;
    this.siguiente = null;   // puntero al siguiente nodo
  }
}


/* ─────────────────────────────────────────────────────────────
   PILA  (Stack)  —  LIFO  (Last In, First Out)
   ─────────────────────────────────────────────────────────────
   Uso en SIGPQR:
     Cada PQR tiene su propia pila de historial.
     Al cambiar el estado se APILA un registro nuevo.
     La CIMA = estado más reciente.

   Complejidades:
     apilar()    → O(1)
     desapilar() → O(1)
     verCima()   → O(1)
     aLista()    → O(n)
─────────────────────────────────────────────────────────────── */
class Pila {
  constructor() {
    this.cima    = null;
    this.tamanio = 0;
  }

  estaVacia() {
    return this.cima === null;
  }

  /** Inserta dato en la cima. O(1) */
  apilar(dato) {
    const nuevo   = new Nodo(dato);
    nuevo.siguiente = this.cima;
    this.cima     = nuevo;
    this.tamanio += 1;
  }

  /** Elimina y retorna el dato de la cima. O(1) */
  desapilar() {
    if (this.estaVacia()) return null;
    const dato    = this.cima.dato;
    this.cima     = this.cima.siguiente;
    this.tamanio -= 1;
    return dato;
  }

  /** Consulta la cima sin eliminarla. O(1) */
  verCima() {
    return this.estaVacia() ? null : this.cima.dato;
  }

  /** Retorna array con todos los elementos: cima → base. O(n) */
  aLista() {
    const resultado = [];
    let actual = this.cima;
    while (actual !== null) {
      resultado.push(actual.dato);
      actual = actual.siguiente;
    }
    return resultado;
  }
}


/* ─────────────────────────────────────────────────────────────
   COLA  (Queue)  —  FIFO  (First In, First Out)
   ─────────────────────────────────────────────────────────────
   Uso en SIGPQR:
     Al radicar una PQR se ENCOLA.
     El funcionario siempre atiende el FRENTE (la más antigua).
     Garantiza equidad ciudadana.

   Complejidades:
     encolar()    → O(1)
     desencolar() → O(1)
     verFrente()  → O(1)
     aLista()     → O(n)
─────────────────────────────────────────────────────────────── */
class Cola {
  constructor() {
    this.frente  = null;
    this.final   = null;
    this.tamanio = 0;
  }

  estaVacia() {
    return this.frente === null;
  }

  /** Agrega dato al final. O(1) */
  encolar(dato) {
    const nuevo = new Nodo(dato);
    if (this.estaVacia()) {
      this.frente = this.final = nuevo;
    } else {
      this.final.siguiente = nuevo;
      this.final           = nuevo;
    }
    this.tamanio += 1;
  }

  /** Elimina y retorna el dato del frente. O(1) */
  desencolar() {
    if (this.estaVacia()) return null;
    const dato    = this.frente.dato;
    this.frente   = this.frente.siguiente;
    if (this.frente === null) this.final = null;
    this.tamanio -= 1;
    return dato;
  }

  /** Consulta el frente sin eliminarlo. O(1) */
  verFrente() {
    return this.estaVacia() ? null : this.frente.dato;
  }

  /** Retorna array con todos los elementos: frente → final. O(n) */
  aLista() {
    const resultado = [];
    let actual = this.frente;
    while (actual !== null) {
      resultado.push(actual.dato);
      actual = actual.siguiente;
    }
    return resultado;
  }
}


/* ─────────────────────────────────────────────────────────────
   Exportar para uso en otros scripts
─────────────────────────────────────────────────────────────── */
// Instancias globales de demostración (accesibles desde consola)
window.SIGPQR = window.SIGPQR || {};
window.SIGPQR.Nodo  = Nodo;
window.SIGPQR.Pila  = Pila;
window.SIGPQR.Cola  = Cola;

// Demo rápida en consola (útil para mostrarle al profesor)
console.group('%c SIGPQR — Estructuras de Datos cargadas', 'color:#2563eb;font-weight:700;');
console.log('%c Pila (LIFO) y Cola (FIFO) disponibles en window.SIGPQR', 'color:#64748b;');
console.log('%c Ejemplo: const p = new window.SIGPQR.Pila()', 'color:#64748b;');
console.groupEnd();