import uuid

# =====================================================================
# SIMULACIÓN DE MICROSERVICIOS (BACKEND)
# =====================================================================

class ServicioEbooks:
    """Simula un microservicio con una Interfaz Específica (Estilo Objeto Remoto)"""
    def __init__(self):
        # Base de datos simulada en el servidor (Objeto con estado)
        self._inventario = {
            "1": {"titulo": "Sistemas Distribuidos 101", "precio": 25.0},
            "2": {"titulo": "El mito del mes hombre", "precio": 30.0}
        }
        self._pedidos = {}

    # --- INTERFAZ ESPECÍFICA ---
    def obtener_detalles_libro(self, libro_id):
        return self._inventario.get(libro_id, None)

    def registrar_orden_compra(self, libro_id, cantidad):
        if libro_id in self._inventario:
            id_pedido = str(uuid.uuid4())[:8]
            total = self._inventario[libro_id]["precio"] * cantidad
            self._pedidos[id_pedido] = {"libro_id": libro_id, "cantidad": cantidad, "total": total}
            return {"id_pedido": id_pedido, "total": total, "estado": "creado"}
        return {"error": "Libro no encontrado"}


class ServicioRestEbooks:
    """Simula un microservicio accesible mediante una Interfaz Uniforme (Estilo REST)"""
    def __init__(self):
        self._recursos = {
            "/libros/1": {"titulo": "Sistemas Distribuidos 101", "precio": 25.0},
            "/libros/2": {"titulo": "El mito del mes hombre", "precio": 30.0},
            "/pedidos": {}
        }

    # --- INTERFAZ UNIFORME (Solo 4 operaciones ficas) ---
    def peticion_http(self, metodo, url, parametros=None):
        metodo = metodo.upper()
        
        if metodo == "GET":
            # Obtener el estado de un recurso
            return self._recursos.get(url, {"error": "404 Not Found"})
            
        elif metodo == "POST":
            # Crear un nuevo recurso
            if url == "/pedidos":
                id_pedido = str(uuid.uuid4())[:8]
                nueva_url = f"/pedidos/{id_pedido}"
                self._recursos[nueva_url] = {
                    "libro_id": parametros.get("libro_id"),
                    "cantidad": parametros.get("cantidad"),
                    "estado": "creado"
                }
                return {"status": "201 Created", "url_recurso": nueva_url}
                
        elif metodo == "PUT":
            # Modificar un recurso existente (Transferir nuevo estado)
            if url in self._recursos:
                self._recursos[url].update(parametros)
                return {"status": "200 OK", "recurso": self._recursos[url]}
                
        elif metodo == "DELETE":
            # Eliminar un recurso
            if url in self._recursos:
                del self._recursos[url]
                return {"status": "200 OK", "mensaje": "Recurso eliminado"}
                
        return {"error": "405 Method Not Allowed o Recurso Inválido"}


# =====================================================================
# SOLUCIÓN EJERCICIO 3: NUEVO MICROSERVICIO
# =====================================================================
class MicroservicioNotificaciones:
    def __init__(self):
        # Base de datos simulada para el historial de envíos
        self._historial_notificaciones = []

    def peticion_http(self, metodo, url, parametros=None):
        metodo = metodo.upper()
        
        if metodo == "POST" and url == "/notificaciones/enviar":
            email = parametros.get("email")
            datos_pedido = parametros.get("datos_pedido")
            
            # Simulacion del cuerpo del mensaje enviado
            log_notificacion = f"Email enviado a [{email}] -> Confirmación del recurso pedido: {datos_pedido}"
            self._historial_notificaciones.append(log_notificacion)
            
            return {
                "status": "202 Accepted", 
                "mensaje": "Notificacion procesada y enviada correctamente.",
                "log": log_notificacion
            }
            
        return {"error": "405 Method Not Allowed o Endpoint Invalido"}


# =====================================================================
# APLICACIÓN CLIENTE (FRONTEND SIMULADO)
# =====================================================================

if __name__ == "__main__":
    print("--- DEMOSTRACIÓN 1: INTERFAZ ESPECÍFICA (Aproximación a Objeto Remoto) ---")
    srv_especifico = ServicioEbooks()
    
    libro = srv_especifico.obtener_detalles_libro("1")
    print(f"[Cliente] Datos del libro expuesto: {libro}")
    
    pedido = srv_especifico.registrar_orden_compra(libro_id="1", cantidad=2)
    print(f"[Cliente] Resultado del pedido específico: {pedido}\n")


    print("--- DEMOSTRACIÓN 2: INTERFAZ UNIFORME (Estilo REST) ---")
    srv_rest = ServicioRestEbooks()
    
    libro_rest = srv_rest.peticion_http("GET", "/libros/1")
    print(f"[Cliente REST] Recurso obtenido: {libro_rest}")
    
    nuevo_pedido = srv_rest.peticion_http("POST", "/pedidos", {"libro_id": "1", "cantidad": 2})
    print(f"[Cliente REST] Resultado POST: {nuevo_pedido}")

    # === EJERCICIO 2 ===
    url_pedido_creado = nuevo_pedido["url_recurso"]

    print("\n[Ej 2 - PUT] Modificando estado del pedido...")
    resultado_put = srv_rest.peticion_http("PUT", url_pedido_creado, {"estado": "pagado"})
    print(f"[Cliente REST] Resultado PUT: {resultado_put}")

    print("\n[Ej 2 - DELETE] Eliminando el libro 2...")
    resultado_delete = srv_rest.peticion_http("DELETE", "/libros/2")
    print(f"[Cliente REST] Resultado DELETE: {resultado_delete}")

    print("\n[Ej 2 - GET] Verificando eliminación del libro 2...")
    verificacion_get = srv_rest.peticion_http("GET", "/libros/2")
    print(f"[Cliente REST] Resultado GET post-eliminación: {verificacion_get}")


    # =====================================================================
    # EJERCICIO 3: FLUJO DE COMPOSICIÓN DE MICROSERVICIOS
    # =====================================================================
    print("\n--- EJERCICIO 3: COMPOSICIÓN DE MICROSERVICIOS ---")
    
    # 1. Instanciamos el nuevo microservicio
    srv_notificaciones = MicroservicioNotificaciones()
    
    # 2. Consultamos el estado actual del pedido para enviarlo en la notificacion
    info_pedido_actualizado = srv_rest.peticion_http("GET", url_pedido_creado)
    
    # 3. Preparamos los parametros requeridos para el endpoint uniforme
    parametros_notificacion = {
        "email": "estudiante@gmail.com",
        "datos_pedido": info_pedido_actualizado
    }
    
    # 4. Invocamos al servicio de notificaciones usando POST
    print("[Cliente] Solicitando envio de correo de confirmacion...")
    resultado_notificacion = srv_notificaciones.peticion_http(
        "POST", 
        "/notificaciones/enviar", 
        parametros_notificacion
    )
    
    print(f"[Microservicio Notificaciones] Respuesta: {resultado_notificacion['status']}")
    print(f"[Sistema] Log de auditora: {resultado_notificacion['log']}")