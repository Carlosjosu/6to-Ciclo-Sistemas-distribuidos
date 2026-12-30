import socket
import json
import time
from datetime import datetime

HOST = "0.0.0.0"
PUERTO = 5001


def fecha_local(timestamp):
    return datetime.fromtimestamp(timestamp).astimezone().isoformat(
        timespec="milliseconds"
    )


def iniciar_participante():
    ajuste_acumulado = 0.0
    nombre = socket.gethostname().upper()

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as participante:
        participante.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        participante.bind((HOST, PUERTO))

        print("=" * 55)
        print(f" ALGORITMO DE BERKELEY - PARTICIPANTE {nombre}")
        print("=" * 55)
        print(f"Escuchando en {HOST}:{PUERTO}")
        print("Esperando consultas del coordinador PC1...\n")

        try:
            while True:
                datos, direccion = participante.recvfrom(1024)
                mensaje = json.loads(datos.decode("utf-8"))

                if mensaje.get("accion") == "CONSULTA":
                    hora_real = time.time()
                    hora_simulada = hora_real + ajuste_acumulado

                    respuesta = {
                        "accion": "RESPUESTA",
                        "nodo": nombre,
                        "hora": hora_simulada
                    }

                    participante.sendto(
                        json.dumps(respuesta).encode("utf-8"),
                        direccion
                    )

                    print(f"\n[CONSULTA RECIBIDA] {nombre}")
                    print(f"Hora del sistema: {fecha_local(hora_real)}")
                    print(f"Hora reportada: {fecha_local(hora_simulada)}")

                elif mensaje.get("accion") == "AJUSTE":
                    correccion = float(mensaje["correccion"])
                    ajuste_acumulado += correccion

                    hora_real = time.time()
                    hora_ajustada = hora_real + ajuste_acumulado

                    print("\n[AJUSTE RECIBIDO]")
                    print(f"Nodo: {nombre}")
                    print(f"Corrección recibida: {correccion * 1000:.3f} ms")
                    print(f"Ajuste acumulado: {ajuste_acumulado * 1000:.3f} ms")
                    print(f"Hora del sistema: {fecha_local(hora_real)}")
                    print(f"Hora simulada: {fecha_local(hora_ajustada)}")
                    print("-" * 55)

        except KeyboardInterrupt:
            print("\nParticipante detenido.")


if __name__ == "__main__":
    iniciar_participante()
