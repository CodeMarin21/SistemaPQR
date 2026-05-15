
Sistema Inteligente de Gestión de PQR
Aplicación web para la gestión de Peticiones, Quejas, Reclamos y Sugerencias ciudadanas, desarrollada con HTML5, CSS3 y JavaScript puro sin el uso de frameworks ni librerías externas.
El sistema permite a los ciudadanos registrar solicitudes, consultar su estado y seguir el historial de atención. Los funcionarios cuentan con un panel de gestión donde pueden atender los casos según su nivel de urgencia.
Tecnologías utilizadas: HTML5, CSS3, JavaScript ES6+, localStorage para persistencia de datos.
Estructuras de datos implementadas:

Pila (Stack - LIFO): utilizada dentro del modelo PQR para registrar el historial de cambios de estado. Cada nuevo estado se apila con push(), el estado actual se consulta con peek() y el historial completo se recorre con toArray() para renderizar la línea de tiempo.
Cola de Prioridad (PriorityQueue - FIFO): utilizada en el servicio de gestión para organizar la cola de atención del dashboard. Mantiene tres colas internas según el nivel de urgencia (Alta, Media, Baja), garantizando que los casos más críticos se atiendan primero mediante enqueue() y dequeue().

Arquitectura del proyecto: el código está organizado en capas separadas que incluyen estructuras de datos, modelos, servicios, componentes de interfaz y controladores de página, siguiendo una separación de responsabilidades clara.
Paginas del sistema: inicio, registro de usuario, inicio de sesion, formulario de radicacion de PQR, dashboard del funcionario y pagina de seguimiento con linea de tiempo.
