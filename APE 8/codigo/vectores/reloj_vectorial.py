import socket
import threading
import json
import sys

PUERTO = 5003

NODOS = {
    "PC1": "192.168.122.1",
    "PC2": "192.168.122.10",
    "PC3": "192.168.122.11"
}

INDICES = {
    "PC1": 0,
    "PC2": 1,
    "PC3": 2
}

if len(sys.argv) != 2 or sys.argv[1].upper() not in NODOS:
    print("Uso: python3 reloj_vectorial.py PC1|PC2|PC3")
    sys.exit(1)

MI_NODO = sys.argv[1].upper()
INDICE = INDICES[MI_NODO]

vector = [0, 0, 0]
bloqueo = threading.Lock()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind(("0.0.0.0", PUERTO))


def escuchar():
    global vector

    while True:
        try:
            datos, direccion = sock.recvfrom(4096)
            mensaje = json.loads(datos.decode("utf-8"))

            emisor = mensaje["emisor"]
            contenido = mensaje["mensaje"]
            vector_recibido = mensaje["vector"]

            if emisor not in NODOS or len(vector_recibido) != 3:
                continue

            with bloqueo:
                vector = [
                    max(vector[i], int(vector_recibido[i]))
                    for i in range(3)
                ]

                vector[INDICE] += 1
                vector_actual = vector.copy()

            print("\n[MENSAJE RECIBIDO]")
            print(f"Emisor: {emisor}")
            print(f"Contenido: {contenido}")
            print(f"Vector recibido: {vector_recibido}")
            print(f"Vector actualizado de {MI_NODO}: {vector_actual}")
            print("\nSeleccione una opción: ", end="", flush=True)

        except Exception as error:
            print(f"\nError al recibir: {error}")


hilo = threading.Thread(target=escuchar, daemon=True)
hilo.start()

print("=" * 50)
print(f" RELOJ VECTORIAL - {MI_NODO}")
print("=" * 50)
print(f"Dirección IP: {NODOS[MI_NODO]}")
print(f"Puerto: {PUERTO}")
print(f"Vector inicial: {vector}")

while True:
    print("\n1. Generar evento local")
    print("2. Enviar mensaje a otro nodo")
    print("3. Consultar vector")
    print("0. Salir")

    opcion = input("Seleccione una opción: ").strip()

    if opcion == "1":
        with bloqueo:
            vector[INDICE] += 1
            actual = vector.copy()

        print(f"\n[EVENTO LOCAL] {MI_NODO}")
        print(f"Vector actual: {actual}")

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
            vector[INDICE] += 1
            vector_envio = vector.copy()

        paquete = {
            "emisor": MI_NODO,
            "mensaje": contenido,
            "vector": vector_envio
        }

        sock.sendto(
            json.dumps(paquete).encode("utf-8"),
            (NODOS[destino], PUERTO)
        )

        print(f"\n[MENSAJE ENVIADO] {MI_NODO} -> {destino}")
        print(f"Contenido: {contenido}")
        print(f"Vector enviado: {vector_envio}")

    elif opcion == "3":
        with bloqueo:
            actual = vector.copy()

        print(f"\nVector actual de {MI_NODO}: {actual}")

    elif opcion == "0":
        print(f"\nFinalizando proceso de {MI_NODO}.")
        sock.close()
        break

    else:
        print("Opción no válida.")

