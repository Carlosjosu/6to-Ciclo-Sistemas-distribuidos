# APE 9: Implementación de algoritmos de exclusión mutua

## 1. Descripción de la actividad

- **Práctica:** APE 9 — Coordinación del acceso a una sección crítica entre procesos distribuidos.
- **Objetivo:** simular y comparar algoritmos de exclusión mutua distribuida y estudiar el fenómeno de inanición.
- **Funcionamiento:** el programa `algoritmos_exclusion.py` crea tres nodos como procesos independientes de Python y los coordina mediante colas de mensajes. Implementa cuatro opciones independientes:
  1. **Servidor centralizado:** un proceso coordinador concede el acceso a la sección crítica a cada nodo y recibe su aviso de liberación.
  2. **Ricart-Agrawala:** tres nodos intercambian solicitudes y respuestas; las marcas de tiempo lógicas y el identificador del nodo ordenan las solicitudes concurrentes.
  3. **Anillo de token:** el permiso circula entre los tres nodos mediante un token.
  4. **Experimento de inanición:** el token sigue circulando mientras los nodos realizan solicitudes con distinta frecuencia; al final se resumen los accesos y los tiempos de espera.
- **Tecnologías utilizadas:** Python 3 y su biblioteca estándar (`multiprocessing`, `threading`, `queue`, `random`, `time`). No usa sockets ni paquetes externos.

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint, Ubuntu, Windows o macOS.
- **Software necesario:** Python 3.8 o superior.
- **Versiones requeridas:** ninguna adicional.
- **Dependencias:** ninguna; solo biblioteca estándar.
- **Servicios externos o infraestructura:** ninguno. Todo se ejecuta en un solo equipo como procesos locales.

Comprobación de Python:

```bash
python3 --version
```

Instalación en Linux Mint/Ubuntu si no está presente:

```bash
sudo apt update
sudo apt install python3
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 9"
```

## 4. Preparación del entorno

No se necesita instalar dependencias ni crear un entorno virtual.

- **Obligatorio:** Python 3.
- **Opcional:** ninguno.
- **Ya incluido en el sistema:** el documento `APE9.pdf`, que contiene la guía y el reporte con el procedimiento, el análisis y los resultados del experimento de inanición.
- **Servicios que deben estar activos:** ninguno.

## 5. Configuración inicial

No hay IP, puertos, variables de entorno ni credenciales. El programa no lee archivos de configuración: los parámetros de la simulación (tres nodos, dos intentos de acceso por nodo en centralizado y token, seis vueltas en el experimento de inanición) están definidos en el propio código.

Puedes revisar o ajustar esos valores en `algoritmos_exclusion.py` si quieres experimentar, por ejemplo `num_nodes`, `for _ in range(2)` o `rounds = 6`. No es necesario modificar nada para reproducir la práctica.

## 6. Ejecución paso a paso

Desde la carpeta `APE 9`:

```bash
python3 algoritmos_exclusion.py
```

En Windows puedes usar `python algoritmos_exclusion.py`. También puedes ejecutarlo desde la raíz del repositorio con `python3 "APE 9/algoritmos_exclusion.py"`.

El programa muestra el menú:

```text
--- Práctica de Exclusión Mutua Distribuida ---
1. Servidor Centralizado
2. Ricart y Agrawala
3. Anillo de Token
4. Experimento de inanición (Anillo de Token)
Seleccione una opción (1-4):
```

Escribe `1`, `2`, `3` o `4` y presiona `Enter`. Las opciones son independientes: ejecútalas por separado y espera a que los procesos terminen antes de repetir.

- **Opción 1:** verás mensajes `[Centralizado]` de solicitud, otorgamiento, entrada y salida de la sección crítica para los nodos 0, 1 y 2.
- **Opción 2:** verás mensajes de solicitud, respuesta y acceso de cada nodo según el orden `(timestamp, identificador)`.
- **Opción 3:** el token circula por los nodos 0 → 1 → 2 → 0; cada nodo entra a la sección crítica dos veces.
- **Opción 4:** se ejecutan 6 vueltas; el Nodo 0 solicita en todas, los nodos 1 y 2 en vueltas alternas. Al final se muestra un resumen por nodo con número de accesos, espera media y espera máxima.

Para detener una ejecución que no finalice, usa `Ctrl+C`.

## 7. Verificación de resultados

- En las opciones 1 a 3, cada sección crítica debe estar ocupada por un solo nodo a la vez: no deben intercalarse las líneas `ENTRANDO` y `SALIENDO` de dos nodos distintos.
- Cada nodo completa sus dos accesos en las opciones 1 y 3.
- En la opción 4, el resumen debe mostrar accesos para los tres nodos (el Nodo 0 con 6 accesos; los nodos 1 y 2 con 3 cada uno, si la ejecución termina completa) y una conclusión que indica si se observó o no inanición.
- El orden exacto de los mensajes y los tiempos de espera varían en cada ejecución por el uso de pausas aleatorias. Esto es esperado.

Además, el documento `APE9.pdf` incluye la metodología y resultados del experimento de inanición, y señala los espacios donde deben incorporarse capturas de consola. Ábrelo con un lector de PDF (por ejemplo `evince APE9.pdf`) para contrastar el reporte.

## 8. Solución de problemas

- **`python3: command not found`:** instala Python 3 (sección 2).
- **El programa no responde o parece quedarse esperando:** la opción 2 usa una barrera para que los tres nodos arranquen coordinados; en equipos muy lentos puede tardar. Espera unos segundos o detén con `Ctrl+C` y vuelve a ejecutar.
- **La opción 4 informa que los resultados no coinciden con los accesos esperados:** puede ocurrir si se interrumpe la ejecución o el equipo está muy cargado y expira la espera de recuperación de resultados. Vuelve a ejecutarla sin otros procesos pesados.
- **`EOFError` al ejecutar sin terminal interactiva:** el programa usa `input()`; ejecútalo desde una terminal normal, no desde un entorno que cierre la entrada estándar.
- **Quieres comparar con el informe:** abre `APE9.pdf`; los tiempos de tu ejecución variarán respecto a los del documento por las pausas aleatorias.

## 9. Cierre y limpieza

Todos los procesos hijos terminan al finalizar cada opción. Si interrumpes con `Ctrl+C`, el sistema operativo puede dejar procesos hijos brevemente; espera unos segundos o ciérralos si es necesario. No se generan archivos temporales ni bases de datos en esta práctica.

## 10. Estructura del proyecto

```text
APE 9/
├── README.md
├── APE9.pdf                  # Guía y reporte con metodología y resultados
└── algoritmos_exclusion.py   # Menú con los tres algoritmos y el experimento de inanición
```
