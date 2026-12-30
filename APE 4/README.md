# APE 4: Asignación distribuida de pedidos

## 1. Descripción de la actividad

- **Práctica:** APE 4 — Sistema distribuido de delivery con comunicación entre procesos.
- **Objetivo:** repartir pedidos entre workers mediante distintos criterios de selección y medir el comportamiento de cada estrategia.
- **Funcionamiento:** el flujo es

  ```text
  Generador -> Queue IPC -> Procesador -> Gateway -> Worker TCP -> ACK
  ```

  El generador crea pedidos simulados (cliente, distancia, prioridad, peso, timestamp); el procesador los toma de una cola IPC; el Gateway elige un worker con `ia`, `round_robin`, `menor_carga` o `mas_cercano`, envía el pedido por TCP, espera el ACK, actualiza cargas y reintenta si un worker está caído. Las métricas se guardan en CSV.
- **Tecnologías utilizadas:** Python 3.11, `requests`, IPC con `multiprocessing`, sockets TCP, Docker/Docker Compose (opcional), Open WebUI/API compatible con OpenAI (solo modo `ia`).

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint o Ubuntu como referencia; también Windows/macOS.
- **Software necesario:** Python 3.11 o superior (el código usa la biblioteca estándar y `requests`).
- **Dependencias Python:** `requests` (en `requirements.txt`).
- **Puertos locales:** `7001` y `7002` para los dos workers TCP.
- **Servicios externos:** solo para el modo `ia`: acceso HTTP a un servidor Open WebUI (o compatible OpenAI) y una API key válida. Ejemplo de `.env.example`: `IA_URL=http://ip_servidor:3000`, `IA_MODEL=qwen3-coder:30b`.
- **Docker Compose:** opcional, para ejecutar workers y central en contenedores.

Instalación de Python y venv en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install python3 python3-venv
python3 --version
```

Instalación opcional de Docker Compose:

```bash
sudo apt update
sudo apt install docker.io docker-compose-plugin
sudo systemctl enable --now docker
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 4"
```

## 4. Preparación del entorno

- **Obligatorio:** Python 3.11+, entorno virtual recomendado y `requests`.
- **Opcional:** Docker Compose; acceso a Open WebUI para el modo `ia`.
- **Ya incluido en el proyecto:** `requirements.txt`, `.env.example`, Dockerfiles y archivos Compose.
- **Servicios que deben estar activos:** los dos workers TCP antes de lanzar el proceso central. Para modo `ia`, además, el servidor de IA.

Desde la carpeta `APE 4`:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edita `.env`. La API key debe escribirse solamente en ese archivo local (nunca en Git):

```env
IA_URL=http://10.20.202.199:3000
IA_API_KEY=CLAVE_REAL_ENTREGADA_POR_EL_DOCENTE
IA_MODEL=qwen3-coder:30b
IA_API_STYLE=openai
IA_TIMEOUT=20
WORKER_TIMEOUT=10
MODO=ia
WORKERS=W1=127.0.0.1:7001:1:1,W2=127.0.0.1:7002:8:7
RESULTADOS_DIR=resultados
```

`IA_URL` y `IA_API_KEY` son valores de ejemplo/plantilla: usa la URL y la clave reales que te entreguen. No uses `<` ni `>` en el valor de `IA_API_KEY` cuando cargues el archivo con `source`, porque Bash los interpreta como redirecciones.

## 5. Configuración inicial

| Variable | Significado | Ejemplo local |
|---|---|---|
| `IA_URL` | URL base del servidor de IA (modo `ia`) | `http://<IP_SERVIDOR>:3000` |
| `IA_API_KEY` | Clave de la API de IA | valor local, no versionado |
| `IA_MODEL` | Modelo a consultar | `qwen3-coder:30b` |
| `IA_API_STYLE` | Estilo de API (`openai`) | `openai` |
| `IA_TIMEOUT` | Timeout de la consulta a IA (s) | `20` |
| `WORKER_TIMEOUT` | Timeout TCP hacia workers (s) | `10` |
| `WORKERS` | Lista `ID=host:puerto:x:y` separada por comas | `W1=127.0.0.1:7001:1:1,W2=127.0.0.1:7002:8:7` |
| `RESULTADOS_DIR` | Carpeta de salida de los CSV | `resultados` |
| `MODO` | Modo por defecto si no se pasa `--modo` | `ia` o `round_robin` |

Carga la configuración antes de ejecutar:

```bash
set -a
source .env
set +a
```

Si vas a probar en local sin IA, define `WORKERS` con `127.0.0.1` como se muestra arriba. Si los workers están en otras máquinas, usa sus IP reales (`host` en `WORKERS`) y permite el puerto TCP correspondiente en el firewall. No supongas que la IP `10.20.202.199` del ejemplo funcione en tu red: es la del laboratorio original.

## 6. Ejecución paso a paso

Se necesitan **tres terminales** porque los dos workers deben permanecer escuchando mientras el proceso central genera y distribuye pedidos. En todas activa el entorno virtual y carga `.env` desde `APE 4`:

```bash
cd "APE 4"
source .venv/bin/activate
set -a
source .env
set +a
```

### Terminal 1: worker W1 (iniciar primero)

```bash
python3 worker/worker.py --id W1 --port 7001 --x 1 --y 1
```

### Terminal 2: worker W2

```bash
python3 worker/worker.py --id W2 --port 7002 --x 8 --y 7
```

Ambos workers muestran que están escuchando en su puerto. Déjalos abiertos.

### Terminal 3: central con reglas (sin IA)

```bash
export WORKERS="W1=127.0.0.1:7001:1:1,W2=127.0.0.1:7002:8:7"

python3 -m central.main \
  --modo round_robin \
  --pedidos 4 \
  --generadores 1 \
  --intervalo 0.2
```

Debes observar logs `[GEN]`, `[PROC]`, `[GATEWAY]` y `[WORKER W1/W2]`. El resultado queda en:

```bash
cat resultados/resultados_round_robin.csv
```

### Terminal 3 alternativa: prueba con IA

Verifica primero la conectividad y el modelo:

```bash
set -a
source .env
set +a

curl --connect-timeout 5 \
  -H "Authorization: Bearer $IA_API_KEY" \
  "$IA_URL/api/models"
```

La respuesta debe incluir el modelo configurado (`qwen3-coder:30b` en el ejemplo). Después ejecuta:

```bash
python3 -m central.main \
  --modo ia \
  --pedidos 4 \
  --generadores 1 \
  --intervalo 0.2
```

Una decisión exitosa muestra `[IA] decisión ...` y registra `decision=ia`. Si la IA no responde, hay un error HTTP o devuelve JSON inválido, se muestra `[IA] ... usando fallback` y el sistema usa `menor_carga`.

```bash
cat resultados/resultados_ia.csv
```

### Comparar modos

Con los workers activos:

```bash
for modo in round_robin menor_carga mas_cercano; do
  python3 -m central.main --modo "$modo" --pedidos 30 --generadores 3 --intervalo 0.2
done
```

El modo `ia` requiere además una API key válida y acceso al servidor.

### Detención

El proceso central termina solo al completar los pedidos. Detén cada worker con `Ctrl+C`.

### Docker Compose

Docker inicia los dos workers y el central sin usar tres terminales. Desde `APE 4`:

```bash
cp .env.example .env
# Edita .env y coloca la API key si usarás modo ia.
docker compose up --build
```

En Docker, `docker-compose.yml` reemplaza `WORKERS` por los nombres internos `worker1` y `worker2`. No uses esos nombres para la ejecución local. Para una prueba puntual:

```bash
docker compose run --rm central \
  --modo round_robin \
  --pedidos 4 \
  --generadores 1 \
  --intervalo 0.2
```

Detén los servicios con `docker compose down`. Los CSV persisten en `./resultados/`.

### Worker en otra computadora

En la computadora del worker:

```bash
WORKER_ID=W2 WORKER_X=8 WORKER_Y=7 \
docker compose -f docker-compose.worker.yml up --build -d
```

En la computadora central, configura `WORKERS` con IPs reales:

```env
WORKERS=W1=192.168.1.20:7001:1:1,W2=192.168.1.21:7001:8:7
```

El puerto TCP `7001` debe estar permitido por el firewall de la máquina del worker.

## 7. Verificación de resultados

- Cada pedido aparece generado, procesado, asignado a un worker y confirmado con ACK.
- Se crea un archivo CSV por modo en `resultados/` con las columnas:

  ```text
  id,modo,worker,decision,t_decision,t_total,carga_en_decision,distancia
  ```

- Al final del proceso central se imprime un resumen de métricas.
- Alternativamente, si detienes un worker y lanzas una prueba, el Gateway debe registrar el reintento/fallo hacia ese worker (`WORKER_TIMEOUT`).
- Comprueba que los workers siguen escuchando:

  ```bash
  ss -ltnp | grep -E "7001|7002"
  ```

## 8. Solución de problemas

- **`ModuleNotFoundError: No module named 'requests'`:** activa el entorno virtual e instala `pip install -r requirements.txt`.
- **`Connection refused` / el central no conecta con workers:** verifica el orden (workers primero), que los puertos `7001`/`7002` coincidan con `WORKERS`, que los workers estén activos y que el firewall permita esos puertos.
- **`cp .env.example .env` ya existe:** no lo sobrescribas si ya tienes configuración; edita el existente.
- **La IA siempre usa fallback:** revisa `IA_URL`, `IA_API_KEY`, `IA_MODEL` y la conectividad con el `curl` de la sección 6. Sin acceso al servidor el sistema sigue funcionando con `menor_carga`.
- **Error de Bash por `<` o `>` en `.env`:** la clave no debe contener esos caracteres ni usar marcadores tipo `<CLAVE>` al hacer `source .env`.
- **Puerto ocupado en Docker:** otro contenedor o proceso usa `7001`/`7002`/`5672`; detenlo o ajusta los puertos.
- **CSV no aparece:** verifica que `RESULTADOS_DIR` sea escribible y que el proceso central haya terminado sin errores.
- **Docker en `worker` remoto:** usa `WORKER_PORT=7001` (el compose publica `7001:7001`); en `WORKERS` de la central indica `IP:7001`.

## 9. Cierre y limpieza

- Detén workers y central con `Ctrl+C`; los procesos centrales terminan solos.
- En Docker: `docker compose down` y, si usaste el worker remoto, `docker compose -f docker-compose.worker.yml down`.
- No elimines `.env` si quieres conservar tu API key local; nunca lo subas al repositorio. Los CSV de `resultados/` quedan ignorados por Git.

Comprueba las reglas de ignorado antes de publicar:

```bash
git check-ignore -v --no-index \
  .env resultados/resultados_ia.csv central/__pycache__/cache.pyc
```

Si un archivo privado ya fue agregado al índice, quítalo sin borrarlo localmente:

```bash
git rm --cached -- .env
git rm -r --cached -- resultados
```

Nunca incluyas una API key en commits, capturas, logs o archivos de resultados.

## 10. Estructura del proyecto

```text
APE 4/
├── README.md
├── .env.example                # Plantilla de configuración (sin claves reales)
├── .gitignore                  # Excluye .env, resultados y cachés
├── requirements.txt            # requests
├── docker-compose.yml          # Dos workers + central en contenedores
├── docker-compose.worker.yml   # Worker remoto
├── docker/
│   ├── Dockerfile.central
│   └── Dockerfile.worker
├── central/
│   ├── main.py                 # Orquesta generadores, procesador, gateway y métricas
│   ├── config.py               # Lectura de variables de entorno
│   ├── generador.py            # Crea pedidos simulados
│   ├── procesador.py           # Consume la cola IPC
│   ├── gateway.py              # Selección de worker y envío TCP
│   ├── agente_ia.py            # Cliente para Open WebUI/API compatible OpenAI
│   ├── metricas.py             # Genera CSV y resumen
│   ├── protocolo.py            # Serialización de mensajes TCP
│   └── reglas.py               # Estrategias round_robin, menor_carga, mas_cercano
└── worker/
    └── worker.py               # Servidor TCP que atiende pedidos y responde ACK
```
