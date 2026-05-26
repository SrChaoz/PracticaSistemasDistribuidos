# cliente.py
import socket
import json

def realizar_peticion_red(puerto, metodo, url, parametros=None):
    HOST = '127.0.0.1'
    payload = {"metodo": metodo, "url": url, "parametros": parametros or {}}
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((HOST, puerto))
        sock.sendall(json.dumps(payload).encode('utf-8'))
        respuesta = sock.recv(4096).decode('utf-8')
        return json.loads(respuesta)
    except ConnectionRefusedError:
        return {"error": f"No se pudo conectar al servidor en el puerto {puerto}"}
    finally:
        sock.close()

if __name__ == "__main__":
    PUERTO_EBOOKS = 5000
    PUERTO_NOTIF = 5001

    
    # 1. Obtener libro (Puerto 5000)
    libro = realizar_peticion_red(PUERTO_EBOOKS, "GET", "/libros/1")
    print(f"[Cliente] Datos del libro (Puerto 5000): {libro}")
    
    # 2. Hacer Pedido (Puerto 5000)
    nuevo_pedido = realizar_peticion_red(PUERTO_EBOOKS, "POST", "/pedidos", {"libro_id": "1", "cantidad": 2})
    print(f"[Cliente] Resultado POST (Puerto 5000): {nuevo_pedido}")

    if "url_recurso" in nuevo_pedido:
        url_pedido_creado = nuevo_pedido["url_recurso"]

        # === EJERCICIO 2: PUT y DELETE (Puerto 5000) ===
        print("\n[Ej 2 - PUT] Actualizando pedido...")
        res_put = realizar_peticion_red(PUERTO_EBOOKS, "PUT", url_pedido_creado, {"estado": "pagado"})
        print(f"[Cliente REST] Respuesta PUT: {res_put}")

        print("\n[Ej 2 - DELETE] Eliminando libro 2...")
        res_del = realizar_peticion_red(PUERTO_EBOOKS, "DELETE", "/libros/2")
        print(f"[Cliente REST] Respuesta DELETE: {res_del}")

        # === EJERCICIO 3: NOTIFICACIÓN (Puerto 5001) ===
        print("\n--- EJERCICIO 3: INVOCANDO MICROSERVICIO INDEPENDIENTE ---")
        info_pedido_actualizado = realizar_peticion_red(PUERTO_EBOOKS, "GET", url_pedido_creado)
        
        parametros_notificacion = {
            "email": "estudiante@universidad.edu",
            "datos_pedido": info_pedido_actualizado
        }
        
        # ¡ATENCIÓN! Aquí apuntamos al puerto 5001, un proceso totalmente distinto
        print("[Cliente] Conectándose al Servidor de Notificaciones...")
        res_notif = realizar_peticion_red(PUERTO_NOTIF, "POST", "/notificaciones/enviar", parametros_notificacion)
        
        print(f"[Respuesta Red Puerto 5001]: {res_notif.get('status')}")
        print(f"[Contenido Correo]: {res_notif.get('log')}")