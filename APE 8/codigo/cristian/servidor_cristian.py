import socket
import json
import time
from datetime import datetime

HOST = "0.0.0.0"
PORT = 5000


def fecha_local(timestamp):
    return datetime.fromtimestamp(timestamp).astimezone().isoformat(
        timespec="milliseconds"
    )


def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((HOST, PORT))

        print("=" * 55)
        print(" ALGORITMO DE CRISTIAN - SERVIDOR PC1")
        print("=" * 55)
        print(f"Escuchando en {HOST}:{PORT}")
        print("Esperando solicitudes de los clientes...\n")

        try:
            while True:
                datos, direccion = servidor.recvfrom(1024)

                try:
                    solicitud = json.loads(datos.decode("utf-8"))
                    cliente = solicitud.get("cliente", "Desconocido")
                except (json.JSONDecodeError, UnicodeDecodeError):
                    cliente = "Desconocido"

                # Hora del servidor al recibir la solicitud
                t2 = time.time()

                respuesta = {
                    "servidor": "PC1",
                    "timestamp": t2,
                    "fecha": fecha_local(t2)
                }

                servidor.sendto(
                    json.dumps(respuesta).encode("utf-8"),
                    direccion
                )

                print(f"[SOLICITUD RECIBIDA]")
                print(f"Cliente: {cliente}")
                print(f"Dirección: {direccion[0]}:{direccion[1]}")
                print(f"Hora del servidor (t2): {fecha_local(t2)}")
                print("-" * 55)

        except KeyboardInterrupt:
            print("\nServidor detenido por el usuario.")


if __name__ == "__main__":
    iniciar_servidor()
