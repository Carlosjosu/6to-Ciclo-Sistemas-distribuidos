import socket
import json
import time
import argparse
from datetime import datetime

SERVIDOR = "192.168.122.1"
PUERTO = 5000


def fecha_local(timestamp):
    return datetime.fromtimestamp(timestamp).astimezone().isoformat(
        timespec="milliseconds"
    )


def consultar_hora(nombre_cliente):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
        cliente.settimeout(5)

        solicitud = {
            "cliente": nombre_cliente,
            "mensaje": "Solicitud de hora"
        }

        datos = json.dumps(solicitud).encode("utf-8")

        # t1: instante en que el cliente envía la solicitud
        t1 = time.time()

        cliente.sendto(datos, (SERVIDOR, PUERTO))

        try:
            respuesta, direccion = cliente.recvfrom(1024)

            # t3: instante en que el cliente recibe la respuesta
            t3 = time.time()

        except socket.timeout:
            print("ERROR: el servidor no respondió dentro del tiempo límite.")
            return

        try:
            informacion = json.loads(respuesta.decode("utf-8"))
            t2 = float(informacion["timestamp"])
        except (json.JSONDecodeError, KeyError, ValueError):
            print("ERROR: respuesta inválida del servidor.")
            return

        # Cálculos del algoritmo de Cristian
        rtt = t3 - t1
        retardo = rtt / 2
        hora_ajustada = t2 + retardo

        print("=" * 60)
        print(f" ALGORITMO DE CRISTIAN - CLIENTE {nombre_cliente}")
        print("=" * 60)
        print(f"Servidor consultado: {direccion[0]}")
        print(f"Hora local de envío (t1):       {fecha_local(t1)}")
        print(f"Hora del servidor (t2):         {fecha_local(t2)}")
        print(f"Hora local de recepción (t3):   {fecha_local(t3)}")
        print("-" * 60)
        print(f"RTT:                    {rtt * 1000:.3f} ms")
        print(f"Retardo estimado (RTT/2): {retardo * 1000:.3f} ms")
        print(f"Hora corregida:          {fecha_local(hora_ajustada)}")
        print("=" * 60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Cliente del algoritmo de Cristian"
    )
    parser.add_argument(
        "--nombre",
        default=socket.gethostname(),
        help="Nombre del nodo cliente"
    )

    argumentos = parser.parse_args()
    consultar_hora(argumentos.nombre)
