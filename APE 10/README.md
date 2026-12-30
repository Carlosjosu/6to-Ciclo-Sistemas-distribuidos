# APE 10: Algoritmo de elección de coordinador (Bully)

## 1. Descripción de la actividad

- **Práctica:** APE 10 — Simulación de la falla de un coordinador y el inicio del algoritmo Bully.
- **Objetivo:** modelar un sistema distribuido con cinco procesos (P1 a P5), donde P5 es el coordinador inicial, y observar qué ocurre cuando P5 falla y P2 inicia una elección.
- **Funcionamiento según el código:**
  1. `Main.java` crea cinco objetos `Proceso` activos y marca P5 como coordinador.
  2. Simula la falla de P5 (`setActivo(false)`), lo que además lo desmarca como coordinador.
  3. P2 intenta enviarle un mensaje a P5; `Proceso.enviarMensaje` detecta que el destino está inactivo e imprime `SIN RESPUESTA`.
  4. `iniciarEleccion` recorre los procesos activos con ID mayor que P2 y muestra el mensaje `ELECTION` enviado por P2 hacia cada uno de ellos.
- **Alcance real del código:** es una simulación de consola y de una sola ejecución. La elección imprime los mensajes `ELECTION` a los procesos de mayor ID activos, pero no implementa las respuestas `OK`, la propagación de mensajes entre otros procesos ni la designación final de un nuevo coordinador. Descríbelo así en tus conclusiones.
- **Tecnologías utilizadas:** Java (JDK 21), compilación con `javac` y opcionalmente Docker (`eclipse-temurin:21-jdk`).

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint, Ubuntu, Windows o macOS.
- **Software necesario (opción nativa):** Java JDK 21.
- **Software necesario (opción Docker):** Docker Engine.
- **Versiones requeridas:** JDK 21 para coincidir con el `Dockerfile`; el código no usa características avanzadas y puede compilar con versiones recientes de Java.
- **Dependencias:** ninguna librería externa; solo la biblioteca estándar (`java.util`).
- **Servicios externos o infraestructura:** no requiere red ni varios equipos. Es una simulación dentro de un solo proceso Java.

Instalación de Java en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install openjdk-21-jdk
java -version
javac -version
```

Instalación de Docker en Linux Mint/Ubuntu (opcional):

```bash
sudo apt update
sudo apt install docker.io docker-compose-plugin
sudo systemctl enable --now docker
docker --version
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 10"
```

## 4. Preparación del entorno

- **Obligatorio:** JDK 21 (o Docker si usarás el contenedor).
- **Opcional:** Docker; ambas opciones producen la misma salida porque el `Dockerfile` compila los mismos `.java` y ejecuta `Main`.
- **Ya incluido en el proyecto:** `Main.java`, `Proceso.java`, el `Dockerfile` y archivos `.class` compilados previamente (`Main.class`, `Proceso.class`).
- **Servicios que deben estar activos:** ninguno (si usas Docker, el servicio `docker` debe estar activo).

## 5. Configuración inicial

No hay puertos, IP, variables de entorno ni credenciales. Si deseas modificar el escenario (por ejemplo, cambiar cuántos procesos fallan o desde qué proceso inicia la elección), edita `Main.java`. Los valores actuales son:

- 5 procesos: `P1` a `P5`.
- Coordinador inicial: `P5`.
- Proceso que detecta la falla e inicia la elección: `P2`.

No edites los `.class` directamente; si cambias el código fuente, vuelve a compilar.

## 6. Ejecución paso a paso

### Opción A: con Java instalado (recomendada para inspeccionar el código)

Desde la carpeta `APE 10`:

```bash
javac Main.java Proceso.java
java Main
```

`javac` genera o actualiza `Main.class` y `Proceso.class`. `java Main` ejecuta la simulación y termina automáticamente.

### Opción B: con Docker

Desde la carpeta `APE 10`:

```bash
docker build -t practica-bully .
docker run --rm practica-bully
```

La primera vez descarga la imagen `eclipse-temurin:21-jdk` y compila los archivos dentro de `/app`. El contenedor ejecuta `java Main` y se elimina al terminar gracias a `--rm`.

## 7. Verificación de resultados

La salida esperada (resumida a partir del código) es:

```text
=== SISTEMA INICIAL ===
P1 | Estado: ACTIVO
P2 | Estado: ACTIVO
P3 | Estado: ACTIVO
P4 | Estado: ACTIVO
P5 | Estado: ACTIVO | COORDINADOR

--- FALLA: P5 (Coordinador) se desconecta ---

--- P2 detecta falla al intentar comunicarse con P5 ---
[P2 -> P5] Hola coordinador, ¿estás ahí? | SIN RESPUESTA (destino inactivo)

--- Inicia Algoritmo Bully desde P2 ---
[P2 -> P3] ELECTION
[P2 -> P4] ELECTION
```

Puntos a comprobar:

- En el sistema inicial solo P5 aparece como `COORDINADOR`.
- Tras la falla, P5 queda inactivo y ya no figura como coordinador.
- El mensaje de P2 a P5 indica `SIN RESPUESTA`.
- Solo aparecen mensajes `ELECTION` hacia procesos activos con ID mayor que P2 (P3 y P4); P5 no aparece porque está inactivo.
- No se declara un nuevo coordinador al final: es una limitación del código actual.

## 8. Solución de problemas

- **`javac: command not found`:** instala JDK 21 (sección 2). En algunas distribuciones basta `default-jdk`, pero para coincidir con el Dockerfile usa JDK 21.
- **Error de versión al compilar (`class file has wrong version`):** asegúrate de que `java -version` y `javac -version` apunten a la misma versión (21). Puedes seleccionar la versión con `sudo update-alternatives --config java` y `sudo update-alternatives --config javac`.
- **`Docker daemon is not running`:** inicia el servicio con `sudo systemctl start docker`.
- **`permission denied` al usar `docker`:** agrega tu usuario al grupo `docker` y cierra sesión para aplicarlo:

  ```bash
  sudo usermod -aG docker "$USER"
  ```

- **La salida no termina de elección:** es el comportamiento esperado; el programa solo imprime los mensajes `ELECTION` y finaliza.

## 9. Cierre y limpieza

Los programas terminan solos. No quedan procesos en segundo plano. Si ejecutaste Docker, puedes eliminar la imagen creada para esta práctica:

```bash
docker rmi practica-bully
```

No borres los archivos `.class` del repositorio si quieres mantener el estado original; si recompilaste, Git mostrará cambios en esos binarios. Mantén los archivos fuente (`Main.java`, `Proceso.java`) como referencia.

## 10. Estructura del proyecto

```text
APE 10/
├── README.md
├── Dockerfile      # Imagen eclipse-temurin:21-jdk; compila los .java y ejecuta Main
├── Main.java       # Crea los procesos, simula la falla de P5 e inicia la elección desde P2
├── Proceso.java    # Modelo de nodo: ID, estado activo, coordinador y envío de mensajes
├── Main.class      # Compilación previa de Main.java
└── Proceso.class   # Compilación previa de Proceso.java
```
