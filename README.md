# 6to Ciclo — Sistemas Distribuidos

Repositorio de las actividades prácticas experimentales (APE) de la asignatura
**Sistemas Distribuidos** (6to ciclo). Reúne prácticas teóricas y proyectos
ejecutables sobre arquitecturas distribuidas, comunicación entre procesos,
sincronización, mensajería, microservicios, exclusión mutua, elección de
coordinador, relojes y consenso bizantino.

Cada carpeta `APE N` contiene su propio `README.md` con requisitos,
configuración, ejecución paso a paso, verificación de resultados y solución de
problemas. Este documento es el índice general y punto de partida.

## Objetivo académico

Comprender e implementar los conceptos fundamentales de los sistemas
distribuidos: comunicación cliente-servidor, sincronización de procesos y
relojes, algoritmos de exclusión mutua y elección, mensajería con MQTT/AMQP,
arquitecturas de microservicios y tolerancia a fallos mediante consenso BFT.

## Requisitos generales

Las prácticas tienen requisitos distintos. Instala solo lo que necesite la
actividad que vas a reproducir. Como base en **Linux Mint o Ubuntu**:

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip curl jq
```

Otras herramientas se usan según la práctica:

- **Python 3.8+ / 3.10+ / 3.11+:** APE 2, 4, 5, 6, 8, 9 y scripts de APE 11.
- **Java JDK 21 y Maven 3.9+:** APE 3, 6, 10 y 11.
- **Node.js 20 LTS+ y npm:** APE 3 y 11.
- **Docker / Docker Compose:** APE 4 (opcional), 5, 6, 10 (opcional) y 11 (opcional).
- **PostgreSQL 16 y RabbitMQ 3.13:** APE 11.
- **Lector de PDF:** APE 1, 2, 7 y 9 (documentos de guía/reporte).

No necesitas instalar nada para las actividades teóricas (APE 1 y 7).

## Herramientas y tecnologías utilizadas

| Área | Tecnologías |
|---|---|
| Lenguajes | Python 3, Java 21, JavaScript/JSX |
| Backend | Spring Boot 3.x, Spring Cloud Gateway, Spring AMQP, Spring Data JPA, Flyway |
| Frontend | React 18, Vite 5, Tailwind CSS |
| Mensajería | MQTT (Mosquitto 2.0, `paho-mqtt`), AMQP (RabbitMQ 3, `pika`) |
| Datos | SQLite, PostgreSQL 16 |
| Contenedores | Docker, Docker Compose |
| Red y sistemas | Sockets UDP/TCP, IPC con `multiprocessing`, colas de mensajes |
| Documentación | Markdown, PDF, Mermaid |

## Descarga general del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
```

Cada README indica después cómo entrar a su carpeta:

```bash
cd "APE X"
```

## Índice de actividades

| APE | Tema | Tipo | Documentación |
|---|---|---|---|
| APE 1 | Análisis de arquitecturas distribuidas | Teórica (PDF) | [`APE 1/README.md`](<./APE 1/README.md>) |
| APE 2 | Comunicación cliente-servidor mediante archivos | Python | [`APE 2/README.md`](<./APE 2/README.md>) |
| APE 3 | Sincronización de procesos (5 ejercicios) | Java/Spring Boot + React | [`APE 3/README.md`](<./APE 3/README.md>) |
| APE 4 | Asignación distribuida de pedidos con workers TCP | Python + Docker (opcional) | [`APE 4/README.md`](<./APE 4/README.md>) |
| APE 5 | MQTT, SQLite y puente MQTT → RabbitMQ | Python + Docker | [`APE 5/README.md`](<./APE 5/README.md>) |
| APE 6 | Microservicios consumidores de RabbitMQ | Spring Boot + Python + Docker | [`APE 6/README.md`](<./APE 6/README.md>) |
| APE 7 | Análisis comparativo de algoritmos de sincronización | Teórica (PDF) | [`APE 7/README.md`](<./APE 7/README.md>) |
| APE 8 | Sincronización de relojes (Cristian, Berkeley, Lamport, vectores) | Python + red/UDP | [`APE 8/README.md`](<./APE 8/README.md>) |
| APE 9 | Algoritmos de exclusión mutua e inanición | Python | [`APE 9/README.md`](<./APE 9/README.md>) |
| APE 10 | Elección de coordinador (Bully) | Java + Docker (opcional) | [`APE 10/README.md`](<./APE 10/README.md>) |
| APE 11 | Simulación de consenso BFT y e-commerce distribuido | Java + Spring Boot + React + PostgreSQL + RabbitMQ | [`APE 11/README.md`](<./APE 11/README.md>) |

### Descripción breve de cada actividad

- **APE 1 — Arquitecturas distribuidas:** actividad teórica basada en la guía
  PDF para comparar cliente-servidor, P2P, multicapa y microservicios. No
  requiere ejecutar código.
- **APE 2 — Comunicación por archivos:** un cliente escribe un mensaje en
  `entrada_servidor.txt`, un servidor lo convierte a mayúsculas y escribe la
  respuesta en `salida_servidor.txt`. Requiere Python 3 y dos terminales.
- **APE 3 — Sincronización de procesos:** backend Spring Boot con simulaciones
  de estacionamiento, cajero, productor-consumidor, puente y centro de
  impresión, más frontend React/Vite en `localhost:5173` y API en `localhost:8080`.
- **APE 4 — Asignación distribuida de pedidos:** generador, cola IPC,
  procesador, gateway y dos workers TCP; estrategias `round_robin`,
  `menor_carga`, `mas_cercano` e `ia` (opcional con Open WebUI). Genera CSV de
  métricas.
- **APE 5 — MQTT + SQLite + RabbitMQ:** simulador de sensores de flota,
  suscriptor que almacena en SQLite y alerta, y puente a colas durables de
  RabbitMQ usando Mosquitto y RabbitMQ en Docker.
- **APE 6 — Microservicios con RabbitMQ:** reutiliza el simulador de APE 5 y
  agrega `fleet-monitor` (Spring Boot) con consumidores GPS/alertas,
  notificaciones y API REST; incluye despliegue distribuido en 4 PCs y variante
  con Docker.
- **APE 7 — Análisis de sincronización:** informe PDF comparativo sobre
  Peterson, Dekker, mutex, semáforos, monitores, spinlocks y Ricart-Agrawala.
- **APE 8 — Sincronización de relojes:** cuatro implementaciones independientes
  en Python con sockets UDP: Cristian (puerto 5000), Berkeley (5001), reloj
  lógico de Lamport (5002) y reloj vectorial (5003). Requiere configurar IP y
  varios nodos para Berkeley, Lamport y vectores.
- **APE 9 — Exclusión mutua:** programa interactivo con servidor centralizado,
  Ricart-Agrawala, anillo de token y experimento de inanición mediante procesos
  locales de Python. No requiere dependencias externas.
- **APE 10 — Algoritmo Bully:** simulación Java de cinco procesos donde falla el
  coordinador P5 y P2 inicia la elección; se ejecuta con `javac`/`java` o Docker.
- **APE 11 — Consenso BFT y e-commerce:** simulación de votos honestos y
  bizantinos con verificación de `N >= 3f + 1` (ejecutable con Maven), dentro de
  un sistema de microservicios con PostgreSQL, RabbitMQ y frontend React.

## Recomendaciones para reproducir las prácticas

1. **Empieza por el README de la actividad:** cada uno indica el orden exacto de
   arranque y qué procesos deben quedar abiertos.
2. **Usa terminales separadas** cuando una práctica requiere servidor y cliente,
   workers, brokers o varios servicios. No cierres un proceso mientras otro lo
   necesita.
3. **Adapta direcciones IP y puertos a tu equipo:** APE 8 trae IP de laboratorio
   (`192.168.122.x`) que debes cambiar; APE 4 y 6 usan variables/constantes de
   host; APE 11 usa `.env`. No supongas que la configuración del autor funciona
   en tu red.
4. **No escribas credenciales reales ni API keys en archivos versionados:** usa
   `.env` local (ignorado por Git) y revisa `.gitignore`.
5. **Verifica cada práctica con los comandos y resultados esperados** de la
   sección de verificación de su README antes de pasar a la siguiente actividad.
6. **Detén y limpia** los procesos (`Ctrl+C`) y contenedores (`docker compose
   down`) al terminar. No uses `docker compose down -v` salvo que quieras
   borrar los datos persistidos.
7. **Entornos sin varios equipos:** para APE 6, 8 y 11 puedes usar máquinas
   virtuales o contenedores con red puente. Para Cristian y APE 8 los procesos
   de relojes interactivos necesitan nodos separados porque comparten puerto
   por máquina.

## Notas de auditoría

- Todas las carpetas presentes son APE 1 a APE 11.
- Las prácticas APE 1 y APE 7 son teóricas y no contienen código ejecutable.
- Las instrucciones se basan en el código y documentos reales del repositorio.
  Las verificaciones que requieren varias máquinas o servicios externos no se
  ejecutaron durante la documentación y así se indica en cada README cuando
  corresponde.
- Algunas prácticas conservan código y credenciales de demostración para
  laboratorio (`guest`/`guest`, `admin`/`admin123`, `admin`); no son aptas para
  producción sin cambiarlas.
