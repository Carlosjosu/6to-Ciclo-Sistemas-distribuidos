import multiprocessing
from multiprocessing import Process, Queue
import random
import threading
import time


# ==========================================
# SECCIÓN CRÍTICA SIMULADA
# ==========================================
def execute_critical_section(node_id, algo_name):
    print(
        f"[{algo_name}] NODO {node_id} ENTRANDO a la Sección Crítica...",
        flush=True,
    )
    time.sleep(random.uniform(0.5, 1.5))  # Simula trabajo en la SC
    print(
        f"[{algo_name}] NODO {node_id} SALIENDO de la Sección Crítica.",
        flush=True,
    )


# ==========================================
# 1. ALGORITMO SERVIDOR CENTRALIZADO
# ==========================================
def centralized_server(request_q, grant_queues, release_q, num_nodes):
    granted_to = None

    while True:
        # Revisar si algún nodo liberó la sección crítica.
        if not release_q.empty():
            released_node = release_q.get()
            granted_to = None
            print(
                f"[Centralizado] Servidor: Nodo {released_node} liberó la SC.",
                flush=True,
            )

        # Si la sección crítica está libre, atender la siguiente solicitud.
        if granted_to is None and not request_q.empty():
            req_node = request_q.get()
            granted_to = req_node
            grant_queues[req_node].put("GRANT")
            print(
                f"[Centralizado] Servidor: Otorgando SC a Nodo {req_node}",
                flush=True,
            )


def centralized_node(node_id, request_q, grant_q, release_q):
    for _ in range(2):  # Cada nodo intenta entrar dos veces a la SC.
        time.sleep(random.uniform(1, 4))
        print(
            f"[Centralizado] Nodo {node_id} solicitando SC...",
            flush=True,
        )
        request_q.put(node_id)

        msg = grant_q.get()  # Espera hasta recibir la autorización.
        if msg == "GRANT":
            execute_critical_section(node_id, "Centralizado")
            release_q.put(node_id)


def run_centralized():
    num_nodes = 3
    request_q = Queue()
    release_q = Queue()
    grant_queues = [Queue() for _ in range(num_nodes)]

    server = Process(
        target=centralized_server,
        args=(request_q, grant_queues, release_q, num_nodes),
    )
    server.start()

    nodes = [
        Process(
            target=centralized_node,
            args=(i, request_q, grant_queues[i], release_q),
        )
        for i in range(num_nodes)
    ]

    for node in nodes:
        node.start()
    for node in nodes:
        node.join()

    time.sleep(1)
    server.terminate()
    server.join()


# ==========================================
# 2. ALGORITMO RICART Y AGRAWALA
#    Listener asíncrono para procesar mensajes
# ==========================================
def ricart_agrawala_listener(node_id, queues, num_nodes, state_dict):
    while True:
        msg = queues[node_id].get()
        if msg == "STOP":
            break

        msg_type = msg[0]

        if msg_type == "REQUEST":
            src_id, req_time = msg[1], msg[2]

            with state_dict["lock"]:
                state_dict["clock"] = max(state_dict["clock"], req_time) + 1
                curr_clock = state_dict["clock"]
                my_req_time = state_dict["my_req_time"]
                curr_state = state_dict["state"]

                # Diferir la respuesta si el nodo está en la SC o si su
                # solicitud tiene prioridad según (timestamp, identificador).
                defer = (curr_state == "HELD") or (
                    curr_state == "WANTED"
                    and (
                        my_req_time < req_time
                        or (my_req_time == req_time and node_id < src_id)
                    )
                )

                if defer:
                    state_dict["deferred"].append(src_id)
                else:
                    queues[src_id].put(("REPLY", node_id, curr_clock))

        elif msg_type == "REPLY":
            reply_clock = msg[2]
            with state_dict["lock"]:
                state_dict["clock"] = max(state_dict["clock"], reply_clock) + 1
                state_dict["replies_received"] += 1


def ricart_agrawala_node(node_id, queues, num_nodes, barrier):
    state_dict = {
        "clock": 0,
        "state": "RELEASED",
        "my_req_time": 0,
        "replies_received": 0,
        "deferred": [],
        "lock": threading.Lock(),
    }

    listener = threading.Thread(
        target=ricart_agrawala_listener,
        args=(node_id, queues, num_nodes, state_dict),
        daemon=True,
    )
    listener.start()

    for _ in range(2):
        time.sleep(random.uniform(1, 4))

        with state_dict["lock"]:
            state_dict["state"] = "WANTED"
            state_dict["clock"] += 1
            state_dict["my_req_time"] = state_dict["clock"]
            state_dict["replies_received"] = 0
            my_req_time = state_dict["my_req_time"]

        print(
            f"[R&A] Nodo {node_id} solicita SC (Tiempo lógico: {my_req_time})",
            flush=True,
        )

        # Enviar REQUEST a los otros N-1 nodos.
        for i in range(num_nodes):
            if i != node_id:
                queues[i].put(("REQUEST", node_id, my_req_time))

        # Esperar los N-1 mensajes REPLY.
        while True:
            with state_dict["lock"]:
                if state_dict["replies_received"] >= num_nodes - 1:
                    state_dict["state"] = "HELD"
                    break
            time.sleep(0.01)

        execute_critical_section(node_id, "R&A")

        # Al salir, responder las solicitudes que se habían diferido.
        with state_dict["lock"]:
            state_dict["state"] = "RELEASED"
            curr_clock = state_dict["clock"]
            for dest in state_dict["deferred"]:
                queues[dest].put(("REPLY", node_id, curr_clock))
            state_dict["deferred"].clear()

    # Mantener los listeners activos hasta que los tres nodos terminen.
    barrier.wait()

    # Detener el listener de este nodo de forma controlada.
    queues[node_id].put("STOP")
    listener.join()


# ==========================================
# 3. ALGORITMO ANILLO DE TOKEN
# ==========================================
def token_ring_node(node_id, queues, num_nodes, initial_token=False):
    has_token = initial_token

    for _ in range(2):
        if not has_token:
            msg = queues[node_id].get()
            if msg == "TOKEN":
                has_token = True

        # En esta simulación cada nodo tiene alta probabilidad de solicitar SC.
        want_cs = random.choice([True, True, False])
        if want_cs:
            execute_critical_section(node_id, "Anillo")

        # Transferir el token al siguiente nodo del anillo.
        has_token = False
        next_node = (node_id + 1) % num_nodes
        queues[next_node].put("TOKEN")
        print(
            f"[Anillo] Nodo {node_id} pasa Token a Nodo {next_node}",
            flush=True,
        )

        time.sleep(random.uniform(0.5, 1.5))


def run_token_ring():
    num_nodes = 3
    queues = [Queue() for _ in range(num_nodes)]

    # El nodo 0 inicia con el token.
    nodes = [
        Process(
            target=token_ring_node,
            args=(i, queues, num_nodes, i == 0),
        )
        for i in range(num_nodes)
    ]

    for node in nodes:
        node.start()
    for node in nodes:
        node.join()


# ==========================================
# 4. EXPERIMENTO DE INANICIÓN (ANILLO DE TOKEN)
# ==========================================
def starvation_experiment_node(
    node_id, queues, num_nodes, rounds, start_barrier, result_queue
):
    """
    Simula solicitudes persistentes en un anillo de tres nodos.

    El Nodo 0 solicita la SC en cada vuelta. Los nodos 1 y 2 realizan
    solicitudes en vueltas alternas. Todos reciben y reenvían el token
    en cada vuelta, incluso cuando no tienen una solicitud pendiente.
    """
    start_barrier.wait()

    for round_index in range(rounds):
        # El Nodo 0 solicita en todas las vueltas; los otros, en vueltas
        # alternas para representar una carga de solicitudes normal.
        wants_cs = node_id == 0 or round_index % 2 == 0
        request_time = time.monotonic() if wants_cs else None

        if wants_cs:
            print(
                f"[Inanición] Nodo {node_id} solicita SC "
                f"(vuelta {round_index + 1}/{rounds}).",
                flush=True,
            )

        # El Nodo 0 comienza con el token. En las vueltas siguientes,
        # y para los nodos 1 y 2, se espera a recibirlo por la cola.
        if not (node_id == 0 and round_index == 0):
            msg = queues[node_id].get()
            if msg != "TOKEN":
                print(
                    f"[Inanición] Nodo {node_id} recibió un mensaje inesperado: {msg}",
                    flush=True,
                )
                return

        token_time = time.monotonic()

        if wants_cs:
            wait_seconds = token_time - request_time
            print(
                f"[Inanición] Nodo {node_id} obtiene el token; "
                f"esperó {wait_seconds:.3f} s.",
                flush=True,
            )
            execute_critical_section(node_id, "Inanición")
            result_queue.put((node_id, round_index + 1, wait_seconds))
        else:
            print(
                f"[Inanición] Nodo {node_id} recibe el token sin una "
                f"solicitud pendiente.",
                flush=True,
            )

        # El token se transfiere siempre al siguiente nodo. De esta forma,
        # un nodo con solicitudes frecuentes no puede retenerlo para siempre.
        next_node = (node_id + 1) % num_nodes
        queues[next_node].put("TOKEN")
        print(
            f"[Inanición] Nodo {node_id} pasa Token a Nodo {next_node}.",
            flush=True,
        )

        # Pequeña pausa fuera de la sección crítica.
        time.sleep(random.uniform(0.1, 0.3))


def run_starvation_experiment():
    num_nodes = 3
    rounds = 6
    queues = [Queue() for _ in range(num_nodes)]
    start_barrier = multiprocessing.Barrier(num_nodes)
    result_queue = Queue()

    print("\n--- Experimento de inanición: Anillo de Token ---")
    print("Nodo 0: solicita la SC en todas las vueltas.")
    print("Nodos 1 y 2: solicitan la SC en vueltas alternas.")
    print(f"Vueltas por nodo: {rounds}\n")

    nodes = [
        Process(
            target=starvation_experiment_node,
            args=(i, queues, num_nodes, rounds, start_barrier, result_queue),
        )
        for i in range(num_nodes)
    ]

    for node in nodes:
        node.start()
    for node in nodes:
        node.join()

    # Se esperan 6 resultados del Nodo 0 y 3 de cada uno de los otros nodos.
    expected_results = rounds + 2 * ((rounds + 1) // 2)
    records = []
    for _ in range(expected_results):
        try:
            records.append(result_queue.get(timeout=10))
        except Exception as exc:
            print(
                f"[Inanición] No se pudo recuperar un resultado: {exc}",
                flush=True,
            )
            break

    print("\n--- Resumen del experimento ---")
    for node_id in range(num_nodes):
        node_waits = [record[2] for record in records if record[0] == node_id]
        if node_waits:
            average_wait = sum(node_waits) / len(node_waits)
            max_wait = max(node_waits)
            print(
                f"Nodo {node_id}: {len(node_waits)} accesos; "
                f"espera media {average_wait:.3f} s; "
                f"espera máxima {max_wait:.3f} s."
            )
        else:
            print(f"Nodo {node_id}: no se registraron accesos.")

    counts = {node_id: sum(1 for record in records if record[0] == node_id)
              for node_id in range(num_nodes)}
    expected = {0: rounds, 1: (rounds + 1) // 2, 2: (rounds + 1) // 2}

    if all(counts[node_id] == expected[node_id] for node_id in range(num_nodes)):
        print(
            "Conclusión: en esta ejecución no se observó inanición. "
            "Aunque el Nodo 0 solicitó la SC en todas las vueltas, "
            "los nodos 1 y 2 también accedieron cuando realizaron sus solicitudes. "
            "El token continuó circulando por el anillo."
        )
    else:
        print(
            "Conclusión: los resultados no coinciden con todos los accesos "
            "esperados. Revise la salida y repita el experimento."
        )



# ==========================================
# MENÚ PRINCIPAL
# ==========================================
if __name__ == "__main__":
    print("--- Práctica de Exclusión Mutua Distribuida ---")
    print("1. Servidor Centralizado")
    print("2. Ricart y Agrawala")
    print("3. Anillo de Token")
    print("4. Experimento de inanición (Anillo de Token)")

    choice = input("Seleccione una opción (1-4): ").strip()

    if choice == "1":
        run_centralized()
    elif choice == "2":
        num_nodes = 3
        queues = [Queue() for _ in range(num_nodes)]
        barrier = multiprocessing.Barrier(num_nodes)

        nodes = [
            Process(
                target=ricart_agrawala_node,
                args=(i, queues, num_nodes, barrier),
            )
            for i in range(num_nodes)
        ]

        for node in nodes:
            node.start()
        for node in nodes:
            node.join()
    elif choice == "3":
        run_token_ring()
    elif choice == "4":
        run_starvation_experiment()
    else:
        print("Opción no válida.")
