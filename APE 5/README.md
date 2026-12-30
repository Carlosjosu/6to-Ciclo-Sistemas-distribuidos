# APE 5: Mensajería distribuida con MQTT y RabbitMQ

## 1. Descripción de la actividad

- **Práctica 5:** monitoreo de una flota de vehículos refrigerados con mensajería distribuida.
- **Objetivo:** publicar telemetría por MQTT, procesarla y almacenarla localmente, generar alertas y reenviar los eventos relevantes a colas de RabbitMQ para consumo asíncrono.
- **Funcionamiento:** tres vehículos simulados publican GPS, temperatura y combustible por MQTT en topics `flota/{id}/gps`, `flota/{id}/temperatura` y `flota/{id}/combustible`. Un suscriptor guarda los datos en SQLite (`telemetria.db`) y muestra alertas por consola. Un puente reenvía a RabbitMQ el GPS y las alertas con colas durables.
- **Tecnologías utilizadas:** Python 3.10+, `paho-mqtt` 2.x, `pika` 1.3+, SQLite (biblioteca estándar), Mosquitto 2.0, RabbitMQ 3 con panel de administración y Docker Compose.

```mermaid
flowchart LR
    S[simulador_sensores.py] -- "flota/{id}/gps<br/>flota/{id}/temperatura<br/>flota/{id}/combustible" --> M[(Mosquitto<br/>:1883 / :9001 WS)]
    M -- "flota/+/..." --> SUB[suscriptor.py]
    SUB --> DB[(telemetria.db<br/>SQLite)]
    M -- "flota/#" --> B[mqtt_rabbitmq_bridge.py]
    B --> Q1[[cola.gps.telemetria]]
    B --> Q2[[cola.alertas.temperatura]]
    B --> Q3[[cola.combustible.nivel]]
    subgraph RabbitMQ [RabbitMQ :5672 / :15672]
        Q1
        Q2
        Q3
    end
```

### Reglas de negocio

| Sensor | Condición | Acción del suscriptor | Cola en RabbitMQ |
|---|---|---|---|
| GPS | Siempre | Guarda en `gps_data` | `cola.gps.telemetria` |
| Temperatura | > 4 °C | Guarda en `temp_data` y alerta | `cola.alertas.temperatura` (`type: TEMP_ALERT`) |
| Combustible | < 20 % | Guarda en `fuel_data` y alerta | `cola.combustible.nivel` (`type: FUEL_LOW`) |

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint o Ubuntu como referencia; también Windows/macOS con Docker Desktop.
- **Software necesario:**
  - Docker con Docker Compose.
  - Python 3.10 o superior.
- **Dependencias Python:** `paho-mqtt>=2.0,<3` y `pika>=1.3,<2` (archivo `practica5/requirements.txt`).
- **Puertos libres en el equipo:** `1883` (MQTT), `9001` (WebSocket MQTT), `5672` (AMQP) y `15672` (panel RabbitMQ).
- **Servicios externos o infraestructura:** contenedores Mosquitto y RabbitMQ levantados con `practica5/docker-compose.yml`. No requiere otras máquinas.

Instalación en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip docker.io docker-compose-plugin
sudo systemctl enable --now docker
docker --version
docker compose version
python3 --version
```

Si tu usuario no puede ejecutar Docker sin `sudo`:

```bash
sudo usermod -aG docker "$USER"
```

Cierra sesión y vuelve a entrar para aplicar el grupo.

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 5"
```

El proyecto ejecutable está en `APE 5/practica5/`. Todos los comandos de ejecución de este README se indican desde `APE 5`.

## 4. Preparación del entorno

- **Obligatorio:** Docker activo, Python 3.10+ y las dependencias de `requirements.txt`.
- **Opcional:** `mosquitto-clients` o el panel web de RabbitMQ para inspeccionar mensajes; `sqlite3` para consultar la base desde terminal.
- **Ya incluido en el proyecto:** `docker-compose.yml`, configuración de Mosquitto, scripts y `telemetria.db` se crea automáticamente al iniciar el suscriptor.
- **Servicios que deben estar activos:** contenedores `mosquitto_broker` y `rabbitmq_broker`.

Prepara el entorno virtual e instala dependencias:

```bash
cd practica5
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

Levanta los brokers desde `APE 5/practica5`:

```bash
cd practica5
docker compose up -d
cd ..
```

Verifica que ambos contenedores estén activos:

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

Instalación opcional de clientes de inspección en Linux Mint/Ubuntu:

```bash
sudo apt install mosquitto-clients sqlite3
```

## 5. Configuración inicial

Los scripts tienen las direcciones configuradas en constantes al inicio de cada archivo:

| Archivo | Constante | Valor por defecto | Qué cambiar |
|---|---|---|---|
| `practica5/simulador_sensores.py` | `BROKER`, `PUERTO` | `localhost`, `1883` | IP del broker MQTT si no corre en el mismo equipo |
| `practica5/suscriptor.py` | `BROKER`, `PUERTO` | `localhost`, `1883` | Igual que el simulador |
| `practica5/suscriptor.py` | `DB_PATH` | `telemetria.db` | Ruta/nombre del archivo SQLite |
| `practica5/suscriptor.py` | `TEMP_MAXIMA`, `COMBUSTIBLE_MINIMO` | `4.0`, `20.0` | Umbrales de alerta |
| `practica5/mqtt_rabbitmq_bridge.py` | `MQTT_BROKER`, `MQTT_PUERTO` | `localhost`, `1883` | Broker MQTT |
| `practica5/mqtt_rabbitmq_bridge.py` | `RABBIT_HOST`, `RABBIT_PUERTO` | `localhost`, `5672` | Host/puerto de RabbitMQ |
| `practica5/mqtt_rabbitmq_bridge.py` | `RABBIT_USUARIO`, `RABBIT_CLAVE` | `guest`, `guest` | Credenciales de RabbitMQ (las de este compose son `guest`/`guest` en local) |

Si ejecutas los scripts desde otra carpeta, `telemetria.db` se creará en el directorio actual; ejecútalos desde `APE 5/practica5` para que quede junto al proyecto. La configuración de Mosquitto en `practica5/mosquitto/config/mosquitto.conf` habilita el listener MQTT 1883 anónimo y el listener WebSocket 9001. El `docker-compose.yml` publica los puertos al host; si alguno está ocupado, edita el mapeo de puertos y actualiza las constantes de los scripts.

Credenciales de prueba de RabbitMQ (solo para el contenedor local): usuario `guest`, contraseña `guest`, panel <http://localhost:15672>.

## 6. Ejecución paso a paso

Con los brokers ya iniciados (`docker compose up -d`), abre **tres terminales distintas**. En cada una entra a `APE 5/practica5` y activa el entorno virtual:

```bash
cd "APE 5/practica5"
source .venv/bin/activate          # Windows: .venv\Scripts\activate
```

### Terminal 1: suscriptor (iniciar primero)

```bash
python suscriptor.py
```

Crea/usa `telemetria.db`, se suscribe a los tres topics de sensores y queda guardando datos y mostrando alertas.

### Terminal 2: puente MQTT → RabbitMQ

```bash
python mqtt_rabbitmq_bridge.py
```

Se conecta a Mosquitto y RabbitMQ, declara las colas durables y reenvía los mensajes. Déjalo abierto.

### Terminal 3: simulador de sensores

```bash
python simulador_sensores.py
```

Publica cada 5 segundos la telemetría de `VH-001`, `VH-002` y `VH-003`. Déjalo ejecutándose unos segundos o minutos para ver alertas y mensajes en las colas.

### Detención

Detén cada script con `Ctrl+C`. Para apagar los brokers:

```bash
cd "APE 5/practica5"
docker compose down
```

`docker compose down` no borra el volumen `rabbitmq_data`; si quieres conservar los datos, no agregues `-v`.

### Comprobaciones opcionales en paralelo

En una terminal adicional puedes observar los topics MQTT directamente:

```bash
docker exec -it mosquitto_broker mosquitto_sub -t 'flota/#' -v
```

## 7. Verificación de resultados

- **MQTT:** con `docker exec -it mosquitto_broker mosquitto_sub -t 'flota/#' -v` deben aparecer publicaciones de los tres vehículos con topics `flota/VH-00X/gps`, `.../temperatura` y `.../combustible`.
- **Consola del suscriptor:** mensajes de guardado y alertas cuando la temperatura supera 4 °C o el combustible baja de 20 %.
- **SQLite:** las tablas `gps_data`, `temp_data` y `fuel_data` contienen filas. Puedes comprobarlo con:

  ```bash
  python -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(r) for r in c.execute('SELECT * FROM temp_data ORDER BY id DESC LIMIT 5')]"
  ```

  O con `sqlite3 telemetria.db "SELECT * FROM temp_data ORDER BY id DESC LIMIT 5;"` si instalaste `sqlite3`.

- **RabbitMQ:** abre <http://localhost:15672> con `guest`/`guest` y revisa *Queues and Streams*. Deben existir `cola.gps.telemetria`, `cola.alertas.temperatura` y `cola.combustible.nivel` (durables, marcadas con `D`) y acumular mensajes porque en esta práctica no hay consumidores.
- **Consola del puente:** muestra la conexión a MQTT y RabbitMQ y los reenvíos de GPS/alertas.

> La práctica fue diseñada y documentada a partir del código y de las capturas incluidas por los autores. No se afirma haber reejecutado una prueba adicional durante esta documentación.

## 8. Solución de problemas

- **`Bind for 0.0.0.0:5672 failed: port is already allocated`** (o `1883`, `9001`, `15672`): otro contenedor o servicio usa el puerto. Identifícalo con `docker ps` o `ss -ltnp | grep <PUERTO>`, detenlo (`docker stop <contenedor>`) y vuelve a ejecutar `docker compose up -d --force-recreate rabbitmq`.
- **`Cannot connect to the Docker daemon`:** inicia Docker con `sudo systemctl start docker` y, si es necesario, agrega tu usuario al grupo `docker`.
- **`ModuleNotFoundError` para `paho` o `pika`:** no activaste el entorno virtual o faltó `pip install -r requirements.txt`.
- **El suscriptor no muestra datos:** comprueba que Mosquitto esté activo (`docker ps`), que el simulador se esté ejecutando y que `BROKER` sea `localhost` (o la IP correcta del broker).
- **El puente no conecta a RabbitMQ:** RabbitMQ tarda unos segundos en iniciar; espera y reinicia el puente. Verifica `RABBIT_HOST`, puerto `5672` y credenciales `guest`/`guest`. Si el contenedor se reinició con otro volumen o credenciales, revisa `docker logs rabbitmq_broker`.
- **No se generan alertas:** los valores son aleatorios; deja el simulador más tiempo o revisa los umbrales `TEMP_MAXIMA` y `COMBUSTIBLE_MINIMO`.
- **`Address already in use` en los scripts Python:** no apliques configuración de puertos del compose a los scripts; los scripts solo son clientes.

## 9. Cierre y limpieza

- `Ctrl+C` en el simulador, el puente y el suscriptor.
- `cd "APE 5/practica5" && docker compose down` para detener Mosquitto y RabbitMQ.
- Opcionalmente `deactivate` para salir del entorno virtual.
- La base `telemetria.db` y los volúmenes Docker permanecen; si necesitas reiniciar desde cero, detén los procesos y elimina solo el archivo `practica5/telemetria.db` (o usa `docker compose down -v` solo si estás seguro de que no necesitas los datos de RabbitMQ).

## 10. Estructura del proyecto

```text
APE 5/
├── README.md
└── practica5/
    ├── README.md                    # Resumen breve de la práctica
    ├── Capturas/                    # Evidencias de cada actividad
    ├── mosquitto/config/
    │   └── mosquitto.conf           # Listeners 1883 (MQTT) y 9001 (WebSocket)
    ├── docker-compose.yml           # Mosquitto + RabbitMQ
    ├── simulador_sensores.py        # Publica telemetría de 3 vehículos cada 5 s
    ├── suscriptor.py                # Guarda en SQLite y muestra alertas
    ├── mqtt_rabbitmq_bridge.py      # Reenvía GPS y alertas a RabbitMQ
    ├── requirements.txt             # paho-mqtt 2.x, pika 1.3+
    └── telemetria.db                # Se crea al ejecutar el suscriptor (no versionada)
```

## Decisiones de diseño

- **Suscripción en `on_connect`:** si el cliente pierde la conexión con Mosquitto y se reconecta, las suscripciones se renuevan automáticamente; suscribirse una sola vez después de `connect()` las perdería.
- **Colas durables y mensajes persistentes (`delivery_mode=2`):** las colas y los mensajes sobreviven a un reinicio de RabbitMQ, así no se pierden alertas.
- **Heartbeats de pika:** `BlockingConnection` no es thread-safe, así que los callbacks de paho (que corren en otro hilo) solo encolan los mensajes en una `queue.Queue`. El hilo principal es el único que usa pika: publica lo pendiente y llama a `process_data_events()` en cada vuelta, lo que responde los heartbeats aunque no lleguen alertas y evita que RabbitMQ cierre la conexión por inactividad.
- **Consultas parametrizadas (`?`)** en SQLite para evitar inyección SQL, y manejo de JSON inválido o incompleto sin detener el suscriptor.

## Preguntas de control

**1. ¿Diferencias clave entre MQTT y AMQP? ¿Por qué MQTT es más adecuado para IoT?**

| | MQTT | AMQP (RabbitMQ) |
|---|---|---|
| Protocolo | Binario muy ligero, cabecera mínima de 2 bytes, sobre TCP | Más completo y pesado: canales, transacciones, confirmaciones, propiedades por mensaje |
| Patrón | Publicación/suscripción por topics a través de un broker | Colas con enrutamiento flexible (directo, fanout, topic, headers), punto a punto y pub/sub |
| Casos típicos | Sensores, dispositivos con poca batería, CPU o ancho de banda; redes inestables | Integración entre servicios backend, colas de trabajo, procesamiento confiable de tareas |

MQTT es más adecuado para IoT porque consume poco ancho de banda y energía, tolera conexiones intermitentes (keepalive, sesiones persistentes, *last will*) y los dispositivos solo necesitan conocer el broker y el topic. En esta práctica se combinan los dos: MQTT recoge la telemetría de los vehículos y AMQP distribuye a los servicios internos solo lo que requiere procesamiento.

**2. ¿Por qué MQTT usa jerarquías de topics y RabbitMQ usa exchanges, colas y bindings? ¿Ventajas de cada enfoque?**

- **Topics jerárquicos (MQTT):** el enrutamiento está implícito en el nombre (`flota/VH-001/temperatura`) y los suscriptores filtran con comodines (`+` un nivel, `#` varios niveles). Es simple, no requiere configuración previa y escala bien con miles de dispositivos. Su limitación es que el broker no almacena mensajes para consumidores ausentes salvo sesiones persistentes o mensajes *retained*.
- **Exchanges, colas y bindings (RabbitMQ):** separa quién publica (exchange) de dónde se guarda (cola) y cómo se conectan (binding). Permite reglas de enrutamiento complejas, repartir trabajo entre varios consumidores, persistir mensajes y confirmar su procesamiento (*ack*). A cambio, exige declarar y configurar esa topología.

En el proyecto, los topics de MQTT agrupan la telemetría por vehículo y sensor, y el puente la traduce a colas durables específicas por tipo de alerta.

**3. Niveles de QoS en MQTT: ventajas, desventajas y uso en el monitoreo de flota**

| QoS | Garantía | Ventajas | Desventajas | Uso en la flota |
|---|---|---|---|---|
| 0 — *at most once* | Se envía una vez, sin confirmación | Máximo rendimiento, mínimo tráfico | Puede perderse | GPS: se publica cada pocos segundos y una lectura perdida se reemplaza con la siguiente |
| 1 — *at least once* | Se reenvía hasta recibir `PUBACK` | Garantiza la entrega con poco costo extra | Puede llegar duplicado | Temperatura y combustible: una alerta no debe perderse y un duplicado es inofensivo |
| 2 — *exactly once* | Handshake de 4 pasos (`PUBREC`/`PUBREL`/`PUBCOMP`) | Ni pérdidas ni duplicados | Mayor latencia y tráfico | Eventos que no se pueden repetir, como una orden remota de bloqueo del vehículo o un registro de facturación |

En la implementación actual el simulador publica con QoS 0 (valor por defecto) y el suscriptor y el puente se suscriben con QoS 1; como el QoS efectivo es el menor de ambos, para garantizar las alertas habría que publicar temperatura y combustible con `qos=1`.

## Capturas

### Actividad 1 — Mosquitto en Docker

Contenedores activos y configuración con el listener WebSocket en el puerto 9001:

![Brokers activos](practica5/Capturas/1.%20Brokers%20activos.png)

Prueba de publicación y suscripción dentro del broker:

![Prueba publicar y suscribir](practica5/Capturas/1.%20Prueba%20publicar%20y%20suscribir.png)

Topics jerárquicos de los 3 vehículos recibidos por un suscriptor MQTT (`flota/#`):

![Topics MQTT de los 3 vehículos](practica5/Capturas/1.%20Topics%20MQTT%20de%20los%203%20vehiculos.png)

### Actividad 2 — Simulador de sensores

![Simulador de sensores](practica5/Capturas/2.%20Simulador%20de%20sensores.png)

### Actividad 3 — Suscriptor y SQLite

Alertas por consola cuando la temperatura supera 4 °C:

![Suscriptor con alertas](practica5/Capturas/3.%20Suscriptor%20con%20alertas.png)

Alertas de temperatura (> 4 °C) y de combustible bajo (< 20 %) en la consola del suscriptor:

![Alertas de temperatura y combustible](practica5/Capturas/3.%20Alertas%20de%20temperatura%20y%20combustible.png)

Últimas filas almacenadas en cada tabla:

![Consulta SQLite](practica5/Capturas/3.%20Consulta%20SQLite.png)

### Actividad 4 — Puente MQTT → RabbitMQ

Puente reenviando GPS y alertas `TEMP_ALERT` / `FUEL_LOW`:

![Puente MQTT a RabbitMQ](practica5/Capturas/4.%20Puente%20MQTT%20a%20RabbitMQ.png)

Colas durables (`D`) con mensajes en el panel de RabbitMQ:

![Colas en RabbitMQ](practica5/Capturas/4.%20Colas%20en%20RabbitMQ.png)
