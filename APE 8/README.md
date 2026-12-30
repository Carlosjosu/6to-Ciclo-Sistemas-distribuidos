# APE 8: Sincronización de relojes en sistemas distribuidos

## 1. Descripción de la actividad

- **Práctica:** APE 8 — Sincronización de relojes y ordenamiento de eventos.
- **Objetivo:** implementar y observar algoritmos clásicos de sincronización de relojes físicos y lógicos: Cristian, Berkeley, reloj lógico de Lamport y reloj vectorial.
- **Funcionamiento general:** cada algoritmo está implementado en Python con sockets UDP y mensajes JSON. Cristian y Berkeley sincronizan relojes físicos; Lamport y vectores ordenan eventos mediante contadores. Los programas usan la hora del sistema y envían marcas de tiempo entre nodos. Lamport y vectores son interactivos y muestran cómo evoluciona el reloj al ocurrir eventos locales o recibir mensajes.
- **Tecnologías utilizadas:** Python 3 (biblioteca estándar: `socket`, `json`, `threading`, `argparse`, `datetime`). No requiere paquetes externos.

Los cuatro algoritmos son independientes y se ejecutan por separado. A continuación se describen primero los requisitos comunes y luego el procedimiento de cada uno.

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint o Ubuntu como referencia; también funciona en Windows/macOS con Python 3.
- **Software necesario:** Python 3.8 o superior.
- **Versiones requeridas:** ninguna adicional.
- **Dependencias:** ninguna (solo biblioteca estándar).
- **Infraestructura:**
  - **Cristian:** un servidor y uno o varios clientes. Pueden ser máquinas distintas o, con configuración local, el mismo equipo.
  - **Berkeley:** un coordinador y dos participantes en equipos o máquinas virtuales distintas (cada participante debe usar el puerto UDP 5001 en su propio equipo).
  - **Lamport y reloj vectorial:** tres nodos en equipos o máquinas virtuales distintas (cada nodo usa el mismo puerto UDP en su propio equipo; tres procesos en un solo equipo entrarían en conflicto por el puerto 5002 o 5003).
- **Puertos UDP a permitir en el firewall:** `5000` (Cristian), `5001` (Berkeley), `5002` (Lamport), `5003` (vectores).
- **Sin dependencias externas.**

Comprobación de Python:

```bash
python3 --version
```

Instalación en Linux Mint/Ubuntu si falta:

```bash
sudo apt update
sudo apt install python3
```

Si usas firewall UFW en las máquinas participantes (ejecuta en cada máquina que deba recibir tráfico):

```bash
sudo ufw allow 5000/udp
sudo ufw allow 5001/udp
sudo ufw allow 5002/udp
sudo ufw allow 5003/udp
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 8"
```

Todos los comandos siguientes se ejecutan desde la carpeta `APE 8` salvo que se indique otra cosa.

## 4. Preparación del entorno

- **Obligatorio:** Python 3 en cada máquina que ejecutará un nodo.
- **Opcional:** máquinas virtuales o contenedores con red puente si no dispones de varios equipos físicos. Cada nodo debe tener su propia IP accesible por los demás.
- **Ya incluido en el sistema:** los sockets UDP y JSON de la biblioteca estándar.
- **Servicios que deben estar activos:** la red entre los nodos y los puertos UDP abiertos. No hay brokers ni bases de datos.

### Direcciones IP de ejemplo del código

Los archivos traen direcciones de una red de laboratorio que **debes adaptar**:

| Archivo | Constante | Valor de ejemplo en el código |
|---|---|---|
| `codigo/cristian/cliente_cristian.py` | `SERVIDOR` | `192.168.122.1` |
| `codigo/cristian/cliente_cristian.py` | `PUERTO` | `5000` |
| `codigo/berkeley/coordinador_berkeley.py` | `NODOS` | `PC2 -> 192.168.122.10`, `PC3 -> 192.168.122.11` |
| `codigo/berkeley/coordinador_berkeley.py` | `PUERTO` | `5001` |
| `codigo/berkeley/participante_berkeley.py` | `HOST`, `PUERTO` | `0.0.0.0`, `5001` |
| `codigo/lamport/reloj_lamport.py` | `NODOS` | `PC1 -> 192.168.122.1`, `PC2 -> 192.168.122.10`, `PC3 -> 192.168.122.11` |
| `codigo/lamport/reloj_lamport.py` | `PUERTO` | `5002` |
| `codigo/vectores/reloj_vectorial.py` | `NODOS` | `PC1 -> 192.168.122.1`, `PC2 -> 192.168.122.10`, `PC3 -> 192.168.122.11` |
| `codigo/vectores/reloj_vectorial.py` | `PUERTO` | `5003` |

No supongas que estas IP funcionarán en tu red. Sustitúyelas por las IP reales de tus máquinas (por ejemplo, `192.168.1.10`, `192.168.1.11`, `192.168.1.12`).

## 5. Configuración inicial

Antes de ejecutar, identifica la IP de cada máquina con:

```bash
ip -4 addr show
```

Luego edita únicamente las constantes de conexión (no hace falta tocar la lógica):

### Cristian

En `codigo/cristian/cliente_cristian.py`, cambia `SERVIDOR = "192.168.122.1"` por la IP de la máquina donde correrá `servidor_cristian.py`. Ejemplo:

```python
SERVIDOR = "192.168.1.10"
PUERTO = 5000
```

Para probar en una sola máquina, usa `SERVIDOR = "127.0.0.1"`.

### Berkeley

En `codigo/berkeley/coordinador_berkeley.py`, cambia las IP de `NODOS` por las IP de las dos máquinas participantes. Las claves (`PC2`, `PC3`) deben coincidir con el nombre de host que reporta cada participante:

```python
NODOS = {
    "PC2": "192.168.1.11",
    "PC3": "192.168.1.12"
}
PUERTO = 5001
```

El participante obtiene su nombre con `socket.gethostname().upper()`. Si las máquinas no se llaman `PC2` y `PC3`, consulta su nombre real con:

```bash
hostname
```

y actualiza las claves del diccionario `NODOS` para que coincidan exactamente con esos nombres (en mayúsculas). El coordinador descarta respuestas cuyo remitente no coincida con la IP configurada o cuyo `nodo` no esté en `NODOS`.

Para una prueba local del participante, el nombre del equipo también debe figurar como clave en `NODOS`. Ten en cuenta que solo puede escucharse un participante en el puerto 5001 por máquina.

### Lamport y vectores

En `codigo/lamport/reloj_lamport.py` y `codigo/vectores/reloj_vectorial.py`, actualiza el diccionario `NODOS` con las IP reales de las tres máquinas manteniendo las claves `PC1`, `PC2` y `PC3`:

```python
NODOS = {
    "PC1": "192.168.1.10",
    "PC2": "192.168.1.11",
    "PC3": "192.168.1.12"
}
```

Cada máquina debe ejecutar el programa con el identificador que le corresponde (`PC1`, `PC2` o `PC3`).

## 6. Ejecución paso a paso

### 6.1 Algoritmo de Cristian

**Concepto:** el cliente envía una solicitud y registra `t1`; el servidor responde con su hora `t2`; el cliente registra la recepción `t3`, calcula `RTT = t3 - t1`, estima el retardo `RTT/2` y obtiene la hora corregida `t2 + RTT/2`.

**Máquina del servidor (iniciar primero):**

```bash
cd codigo/cristian
python3 servidor_cristian.py
```

Se muestra `ALGORITMO DE CRISTIAN - SERVIDOR PC1`, `Escuchando en 0.0.0.0:5000` y queda esperando solicitudes. Déjalo abierto.

**Máquina cliente (en otra terminal o equipo):**

```bash
cd codigo/cristian
python3 cliente_cristian.py --nombre Cliente1
```

El argumento `--nombre` es opcional; si se omite, usa el nombre de host. El cliente envía una solicitud, imprime `t1`, `t2`, `t3`, el RTT, el retardo y la hora corregida, y termina. Puedes ejecutarlo varias veces o desde varios clientes mientras el servidor siga activo.

**Detención:** el cliente termina solo. En el servidor presiona `Ctrl+C`.

**Resultado esperado:** en el servidor aparece `[SOLICITUD RECIBIDA]` con el cliente, su dirección y la hora `t2`. En el cliente aparecen `Hora local de envío (t1)`, `Hora del servidor (t2)`, `Hora local de recepción (t3)`, `RTT`, `Retardo estimado (RTT/2)` y `Hora corregida`.

### 6.2 Algoritmo de Berkeley

**Concepto:** el coordinador (PC1) consulta la hora de dos participantes; calcula el promedio de los tres relojes; obtiene la corrección de cada nodo (`promedio - hora`) y envía el ajuste a los participantes. El participante suma las correcciones recibidas a un ajuste acumulado y lo aplica a las consultas posteriores (no modifica el reloj del sistema operativo).

**Máquina participante 2 (iniciar antes que el coordinador):**

```bash
cd codigo/berkeley
python3 participante_berkeley.py
```

**Máquina participante 3 (en otra máquina):**

```bash
cd codigo/berkeley
python3 participante_berkeley.py
```

Cada participante muestra su nombre de host, escucha en `0.0.0.0:5001` y espera consultas.

**Máquina del coordinador (PC1):**

```bash
cd codigo/berkeley
python3 coordinador_berkeley.py
```

El coordinador envía `CONSULTA` a todas las IP de `NODOS` y espera respuestas hasta `TIEMPO_ESPERA = 5` segundos. Luego muestra las horas reportadas con su fecha local, el promedio, las correcciones por nodo en milisegundos y envía `AJUSTE` a PC2 y PC3. El coordinador termina al finalizar; los participantes siguen escuchando hasta que los detengas.

**Resultado esperado:** en los participantes aparece `[CONSULTA RECIBIDA]` con hora del sistema y hora reportada, y luego `[AJUSTE RECIBIDO]` con la corrección, el ajuste acumulado y la hora simulada. En el coordinador se muestra `RESULTADO DEL PROMEDIO DE RELOJES`, `DISTRIBUCIÓN DE CORRECCIONES` y `Proceso de Berkeley finalizado.`

**Detención:** detén cada participante con `Ctrl+C`.

> Si el coordinador imprime `ERROR: tiempo de espera agotado` con nodos pendientes, revisa que los participantes estén activos, que las IP coincidan, que el firewall permita UDP 5001 y que el nombre de host del participante coincida con la clave de `NODOS`.

### 6.3 Reloj lógico de Lamport

**Concepto:** cada nodo mantiene un contador. Un evento local lo incrementa en 1; el envío lo incrementa y adjunta la marca; al recibir un mensaje con reloj `R`, el receptor actualiza su reloj a `max(reloj_local, R) + 1`.

**Orden:** inicia los tres nodos antes de enviar mensajes. Cada uno en su propia máquina:

```bash
# En la máquina que hará de PC1
cd codigo/lamport
python3 reloj_lamport.py PC1
```

```bash
# En la máquina PC2
cd codigo/lamport
python3 reloj_lamport.py PC2
```

```bash
# En la máquina PC3
cd codigo/lamport
python3 reloj_lamport.py PC3
```

Si no se pasa `PC1`, `PC2` o `PC3`, el programa muestra `Uso: python3 reloj_lamport.py PC1|PC2|PC3` y termina.

Cada proceso muestra un menú interactivo:

```text
1. Generar evento local
2. Enviar mensaje a otro nodo
3. Consultar reloj lógico
0. Salir
```

Prueba sugerida:

1. En PC1 elige `1` una vez (reloj = 1).
2. En PC1 elige `2`, destino `PC2` y escribe un mensaje (el reloj enviado es 2).
3. En PC2 debe aparecer `[MENSAJE RECIBIDO]` y `Nuevo reloj lógico de PC2: 3` (máximo entre 0 y 2, más 1).
4. En PC2 elige `1` y luego `3` para observar el incremento local.
5. Repite envíos entre nodos y observa que el reloj del receptor siempre avanza por encima del emisor.

**Detención:** elige la opción `0` en cada nodo (cierra el socket y sale). `Ctrl+C` también termina el proceso.

**Resultado esperado:** `[EVENTO LOCAL]`, `[MENSAJE ENVIADO]` con `Reloj lógico enviado`, y en el receptor `[MENSAJE RECIBIDO]` con `Reloj recibido` y `Nuevo reloj lógico de <nodo>`.

### 6.4 Reloj vectorial

**Concepto:** cada nodo mantiene un vector de tres contadores `[PC1, PC2, PC3]`. Un evento local incrementa solo la posición propia; al recibir un vector `V`, el receptor toma el máximo componente a componente entre su vector y `V` y luego incrementa su propia posición.

**Orden:** inicia los tres nodos, cada uno en su máquina:

```bash
# En la máquina PC1
cd codigo/vectores
python3 reloj_vectorial.py PC1
```

```bash
# En la máquina PC2
cd codigo/vectores
python3 reloj_vectorial.py PC2
```

```bash
# En la máquina PC3
cd codigo/vectores
python3 reloj_vectorial.py PC3
```

El menú es el mismo (`1` evento local, `2` enviar, `3` consultar vector, `0` salir). Prueba sugerida:

1. En PC1 elige `1`: vector `[1, 0, 0]`.
2. En PC1 elige `2` hacia PC2: se envía `[2, 0, 0]`.
3. En PC2 debe aparecer `Vector actualizado de PC2: [2, 1, 0]`.
4. En PC2 elige `2` hacia PC3: se envía `[2, 2, 0]`.
5. En PC3 se actualiza a `[2, 2, 1]`.
6. Observa que cada nodo solo incrementa su propio índice y que los vectores recibidos permiten comparar causalidad.

**Detención:** opción `0` en cada nodo o `Ctrl+C`.

## 7. Verificación de resultados

| Algoritmo | Cómo comprobar que funciona |
|---|---|
| Cristian | El cliente imprime `t1`, `t2`, `t3`, un RTT positivo y la hora corregida; el servidor registra la solicitud. |
| Berkeley | El coordinador recibe ambas respuestas, muestra 3 horas y un promedio, y envía ajustes; cada participante muestra `[AJUSTE RECIBIDO]`. |
| Lamport | Tras enviar un mensaje con reloj `k`, el receptor muestra un reloj nuevo igual a `max(reloj_recibido, reloj_anterior) + 1`. |
| Vectorial | El receptor muestra el máximo componente a componente más 1 en su propio índice; el vector inicial es `[0, 0, 0]`. |

Comprobaciones útiles:

- Verificar que los procesos están escuchando en el puerto correcto:

  ```bash
  ss -lunp | grep -E "5000|5001|5002|5003"
  ```

- Comprobar conectividad UDP entre máquinas desde otra máquina (requiere `nc`/netcat instalado):

  ```bash
  nc -u -z <IP_DESTINO> 5000
  ```

  Un resultado sin error indica que el puerto responde a nivel de red; no sustituye la prueba del algoritmo.

> Las pruebas de ejecución de esta práctica fueron verificadas únicamente a nivel de análisis de código y sintaxis, porque los algoritmos requieren varios nodos con direcciones IP configuradas. Si ejecutas las pruebas locales de Cristian con `127.0.0.1`, puedes confirmar el flujo completo en un solo equipo.

## 8. Solución de problemas

- **`ModuloNotFound` / Python ausente:** instala Python 3 (sección 2).
- **Cristian imprime `ERROR: el servidor no respondió dentro del tiempo límite`:** el servidor no está iniciado, la IP de `SERVIDOR` es incorrecta o el firewall bloquea UDP 5000.
- **Berkeley imprime `ERROR: tiempo de espera agotado`:** algún participante no está activo, las IP de `NODOS` no coinciden, el puerto 5001 está bloqueado o el nombre de host del participante no coincide con la clave de `NODOS`. Revisa con `hostname` y edita las claves.
- **Berkeley imprime `ERROR: respuesta inválida recibida`:** otro programa está enviando datos al puerto o el JSON no tiene los campos esperados.
- **`Address already in use` en Lamport o vectores:** ya hay un proceso usando el puerto 5002/5003 en esa máquina. No ejecutes dos nodos distintos en el mismo equipo ni dejes instancias anteriores abiertas. Búscalas con `ss -lunp | grep 5002` y ciérralas.
- **Los mensajes de Lamport/vectores no llegan:** verifica que el destino esté iniciado, que las IP de `NODOS` sean correctas, que el firewall permita UDP 5002/5003 y que el destino use el mismo identificador configurado en su máquina.
- **Los nodos no ven las IP de ejemplo `192.168.122.x`:** son direcciones de una red de laboratorio; cámbialas por las de tu red (sección 5).
- **Máquinas virtuales sin conectividad:** revisa que la red de la VM esté en modo puente (bridge) o que las IP sean accesibles entre anfitrión e invitados. En modo NAT las VMs no son alcanzables desde fuera sin configuración adicional.

## 9. Cierre y limpieza

- Cristian: `Ctrl+C` en el servidor; los clientes terminan solos.
- Berkeley: `Ctrl+C` en cada participante; el coordinador termina solo.
- Lamport y vectores: opción `0` o `Ctrl+C` en cada nodo.

No se generan archivos temporales ni bases de datos. Si editaste las IP para tus pruebas y quieres dejar el código como estaba, puedes revisar los cambios con `git diff` y decidir si los conservas o los reviertes; no hay archivos auxiliares que borrar.

## 10. Estructura del proyecto

```text
APE 8/
├── README.md
└── codigo/
    ├── berkeley/
    │   ├── coordinador_berkeley.py    # Consulta horas, promedio y envía ajustes (UDP 5001)
    │   └── participante_berkeley.py   # Responde hora y acumula ajustes (UDP 5001)
    ├── cristian/
    │   ├── cliente_cristian.py        # Mide RTT y calcula hora corregida (UDP 5000)
    │   └── servidor_cristian.py       # Devuelve su hora t2 (UDP 5000)
    ├── lamport/
    │   └── reloj_lamport.py           # Reloj lógico interactivo por nodo (UDP 5002)
    └── vectores/
        └── reloj_vectorial.py         # Reloj vectorial interactivo por nodo (UDP 5003)
```
