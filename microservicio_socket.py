# servidor_notificaciones.py
import socket
import json

class MicroservicioNotificaciones:
    def __init__(self):
        self._historial = []

    def procesar_peticion(self, solicitud):
        metodo = solicitud.get("metodo", "").upper()
        url = solicitud.get("url", "")
        parametros = solicitud.get("parametros", {})

        if metodo == "POST" and url == "/notificaciones/enviar":
            email = parametros.get("email")
            datos_pedido = parametros.get("datos_pedido")
            log_correo = f"Email enviado a [{email}] -> Confirmación del recurso pedido: {datos_pedido}"
            self._historial.append(log_correo)
            
            return {
                "status": "202 Accepted", 
                "mensaje": "Notificación enviada por el microservicio independiente.",
                "log": log_correo
            }
        return {"error": "404 Not Found o Endpoint Inválido"}

def iniciar_servidor_notificaciones():
    servicio = MicroservicioNotificaciones()
    srv_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    HOST, PORT = '127.0.0.1', 5001
    srv_socket.bind((HOST, PORT))
    srv_socket.listen(5)
    print(f"[MICROSERVICIO NOTIFICACIONES] Corriendo en el puerto {PORT}...")

    try:
        while True:
            conn, addr = srv_socket.accept()
            datos = conn.recv(4096).decode('utf-8')
            if datos:
                solicitud = json.loads(datos)
                respuesta = servicio.procesar_peticion(solicitud)
                conn.sendall(json.dumps(respuesta).encode('utf-8'))
            conn.close()
    except KeyboardInterrupt:
        print("\n[MICROSERVICIO NOTIFICACIONES] Apagado.")
    finally:
        srv_socket.close()

if __name__ == "__main__":
    iniciar_servidor_notificaciones()