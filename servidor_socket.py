# servidor_ebooks.py
import socket
import json
import uuid

class ServicioRestEbooks:
    def __init__(self):
        self._recursos = {
            "/libros/1": {"titulo": "Sistemas Distribuidos 101", "precio": 25.0},
            "/libros/2": {"titulo": "El mito del mes hombre", "precio": 30.0},
            "/pedidos": {}
        }

    def procesar_peticion(self, solicitud):
        metodo = solicitud.get("metodo", "").upper()
        url = solicitud.get("url", "")
        parametros = solicitud.get("parametros", {})

        if metodo == "GET":
            return self._recursos.get(url, {"error": "404 Not Found"})
            
        elif metodo == "POST" and url == "/pedidos":
            id_pedido = str(uuid.uuid4())[:8]
            nueva_url = f"/pedidos/{id_pedido}"
            self._recursos[nueva_url] = {
                "libro_id": parametros.get("libro_id"),
                "cantidad": parametros.get("cantidad"),
                "estado": "creado"
            }
            return {"status": "201 Created", "url_recurso": nueva_url}
            
        elif metodo == "PUT":
            if url in self._recursos:
                self._recursos[url].update(parametros)
                return {"status": "200 OK", "recurso": self._recursos[url]}
                
        elif metodo == "DELETE":
            if url in self._recursos:
                del self._recursos[url]
                return {"status": "200 OK", "mensaje": "Recurso eliminado"}
                
        return {"error": "405 Method Not Allowed o Recurso Inválido"}

def iniciar_servidor_ebooks():
    servicio = ServicioRestEbooks()
    srv_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    HOST, PORT = '127.0.0.1', 5000
    srv_socket.bind((HOST, PORT))
    srv_socket.listen(5)
    print(f"[SERVIDOR LIBROS] Corriendo en el puerto {PORT}...")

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
        print("\n[SERVIDOR LIBROS] Apagado.")
    finally:
        srv_socket.close()

if __name__ == "__main__":
    iniciar_servidor_ebooks()