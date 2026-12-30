import socket
import threading
import json
import sys

PUERTO = 5002

NODOS = {
    "PC1": "192.168.122.1",
    "PC2": "192.168.122.10",
    "PC3": "192.168.122.11"
}

if len(sys.argv) != 2 or sys.argv[1].upper() not in NODOS:
    print("Uso: python3 reloj_lamport.py PC1|PC2|PC3")
    sys.exit(1)

MI_NODO = sys.argv[1].upper()
reloj = 0
bloqueo = threading.Lock()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(("0.0.0.0", PUERTO))


def escuchar():
    global reloj

    while True:
        try:
            datos, direccion = sock.recvfrom(4096)
            mensaje = json.loads(datos.decode("utf-8"))

            reloj_recibido = int(mensaje["reloj"])
            emisor = mensaje["emisor"]
            contenido = mensaje["mensaje"]

            with bloqueo:
                reloj = max(reloj, reloj_recibido) + 1
                reloj_actual = reloj

            print("\n[MENSAJE RECIBIDO]")
            print(f"Emisor: {emisor}")
            print(f"Contenido: {contenido}")
            print(f"Reloj recibido: {reloj_recibido}")
            print(f"Nuevo reloj lógico de {MI_NODO}: {reloj_actual}")
            print("\nSeleccione una opción: ", end="", flush=True)

        except Exception as error:
            print(f"\nError al recibir: {error}")


hilo = threading.Thread(target=escuchar, daemon=True)
hilo.start()

print("=" * 50)
print(f" RELOJ LÓGICO DE LAMPORT - {MI_NODO}")
print("=" * 50)
print(f"Dirección IP: {NODOS[MI_NODO]}")
print(f"Puerto: {PUERTO}")

while True:
    print("\n1. Generar evento local")
    print("2. Enviar mensaje a otro nodo")
    print("3. Consultar reloj lógico")
    print("0. Salir")

    opcion = input("Seleccione una opción: ").strip()

    if opcion == "1":
        with bloqueo:
            reloj += 1
            actual = reloj

        print(f"\n[EVENTO LOCAL] {MI_NODO}")
        print(f"Reloj lógico: {actual}")

    elif opcion == "2":
        print("\nNodos disponibles:")
        for nombre, ip in NODOS.items():
            if nombre != MI_NODO:
                print(f"{nombre}: {ip}")

        destino = input("Enviar a: ").strip().upper()

        if destino not in NODOS or destino == MI_NODO:
            print("Destino no válido.")
            continue

        contenido = input("Escriba el mensaje: ")

        with bloqueo:
            reloj += 1
            marca_tiempo = reloj

        paquete = {
            "emisor": MI_NODO,
            "mensaje": contenido,
            "reloj": marca_tiempo
        }

        sock.sendto(
            json.dumps(paquete).encode("utf-8"),
            (NODOS[destino], PUERTO)
        )

        print(f"\n[MENSAJE ENVIADO] {MI_NODO} -> {destino}")
        print(f"Contenido: {contenido}")
        print(f"Reloj lógico enviado: {marca_tiempo}")

    elif opcion == "3":
        with bloqueo:
            actual = reloj

        print(f"\nReloj lógico actual de {MI_NODO}: {actual}")

    elif opcion == "0":
        print(f"\nFinalizando proceso de {MI_NODO}.")
        sock.close()
        break

    else:
        print("Opción no válida.")
