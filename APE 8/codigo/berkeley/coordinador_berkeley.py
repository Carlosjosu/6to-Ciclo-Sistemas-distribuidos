import socket
import json
import time
from datetime import datetime

NODOS = {
    "PC2": "192.168.122.10",
    "PC3": "192.168.122.11"
}

PUERTO = 5001
TIEMPO_ESPERA = 5


def fecha_local(timestamp):
    return datetime.fromtimestamp(timestamp).astimezone().isoformat(
        timespec="milliseconds"
    )


def iniciar_coordinador():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as coordinador:
        coordinador.bind(("0.0.0.0", 0))
        coordinador.settimeout(TIEMPO_ESPERA)

        print("=" * 60)
        print(" ALGORITMO DE BERKELEY - COORDINADOR PC1")
        print("=" * 60)

        horas = {"PC1": time.time()}
        envios = {}

        # Enviar consultas a los participantes
        for nombre, ip in NODOS.items():
            consulta = {
                "accion": "CONSULTA",
                "coordinador": "PC1"
            }

            envios[nombre] = time.time()

            coordinador.sendto(
                json.dumps(consulta).encode("utf-8"),
                (ip, PUERTO)
            )

            print(f"Consulta enviada a {nombre} ({ip})")

        # Recibir las respuestas
        pendientes = set(NODOS.keys())

        while pendientes:
            try:
                datos, direccion = coordinador.recvfrom(1024)
                respuesta = json.loads(datos.decode("utf-8"))

                nombre = respuesta.get("nodo", "").upper()

                if (
                    nombre in pendientes
                    and direccion[0] == NODOS[nombre]
                    and respuesta.get("accion") == "RESPUESTA"
                ):
                    horas[nombre] = float(respuesta["hora"])
                    rtt = time.time() - envios[nombre]

                    print(f"\n[RESPUESTA RECIBIDA] {nombre}")
                    print(f"Hora reportada: {fecha_local(horas[nombre])}")
                    print(f"RTT: {rtt * 1000:.3f} ms")

                    pendientes.remove(nombre)

            except socket.timeout:
                print("\nERROR: tiempo de espera agotado.")
                print("Nodos sin respuesta:", ", ".join(sorted(pendientes)))
                return

            except (json.JSONDecodeError, KeyError, ValueError):
                print("ERROR: respuesta inválida recibida.")
                return

        # Calcular el promedio de los tres relojes
        promedio = sum(horas.values()) / len(horas)

        print("\n" + "=" * 60)
        print(" RESULTADO DEL PROMEDIO DE RELOJES")
        print("=" * 60)

        for nombre, hora in horas.items():
            print(f"{nombre}: {fecha_local(hora)}")

        print("-" * 60)
        print(f"Promedio: {fecha_local(promedio)}")

        # Calcular la corrección de cada nodo, incluido PC1
        correcciones = {
            nombre: promedio - hora
            for nombre, hora in horas.items()
        }

        print("\n" + "=" * 60)
        print(" DISTRIBUCIÓN DE CORRECCIONES")
        print("=" * 60)

        for nombre, correccion in correcciones.items():
            print(f"\nNodo: {nombre}")
            print(f"Corrección calculada: {correccion * 1000:.3f} ms")

            if nombre == "PC1":
                print("Corrección local simulada.")
                print(f"Hora ajustada: {fecha_local(promedio)}")
            else:
                ajuste = {
                    "accion": "AJUSTE",
                    "correccion": correccion
                }

                coordinador.sendto(
                    json.dumps(ajuste).encode("utf-8"),
                    (NODOS[nombre], PUERTO)
                )

                print("Ajuste enviado correctamente.")

        print("\nProceso de Berkeley finalizado.")
        print("=" * 60)


if __name__ == "__main__":
    iniciar_coordinador()
