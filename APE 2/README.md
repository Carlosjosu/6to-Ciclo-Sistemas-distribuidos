# APE 2: Comunicación cliente-servidor mediante archivos

## 1. Descripción de la actividad

- **Práctica:** APE 002 — Comunicación entre procesos cliente y servidor usando archivos compartidos como canal de mensajes.
- **Objetivo:** demostrar el intercambio de información entre dos procesos mediante archivos de texto, simulando un canal de comunicación y una latencia de red.
- **Funcionamiento:**
  1. El servidor se inicia y revisa cada segundo el archivo `Comunicacion/entrada_servidor.txt`.
  2. El cliente pide un mensaje al usuario y lo escribe en `entrada_servidor.txt`.
  3. El servidor detecta un mensaje nuevo, lo convierte a mayúsculas y escribe el resultado en `Comunicacion/salida_servidor.txt`.
  4. El cliente espera 2 segundos (latencia simulada) y lee `salida_servidor.txt` para mostrar la respuesta.
- **Tecnologías utilizadas:** Python 3 y su biblioteca estándar (`time`, `pathlib`). No usa sockets ni paquetes externos.

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint, Ubuntu, Windows o macOS.
- **Software necesario:** Python 3.8 o superior.
- **Versiones requeridas:** ninguna adicional.
- **Dependencias:** ninguna; solo biblioteca estándar.
- **Servicios externos o infraestructura:** ninguno. Ambos procesos deben ejecutarse sobre el mismo equipo o sobre una carpeta compartida, porque comparten los archivos de `Comunicacion/`.

Verificación de Python:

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
cd "APE 2"
```

## 4. Preparación del entorno

No se necesitan librerías externas ni entornos virtuales.

- **Obligatorio:** Python 3.
- **Opcional:** ninguno.
- **Ya incluido en el sistema:** los archivos de comunicación ubicados en `APE 2_codigo/Comunicacion/`.
- **Servicios que deben estar activos:** ninguno; solo el proceso servidor debe permanecer abierto.

## 5. Configuración inicial

Revisa las rutas de los archivos:

- `APE 2_codigo/Servidor/servidor.py` localiza la carpeta `Comunicacion` a partir de la ubicación del propio archivo. Puede ejecutarse desde cualquier directorio.
- `APE 2_codigo/Cliente/cliente.py` usa rutas relativas `../Comunicacion/entrada_servidor.txt` y `../Comunicacion/salida_servidor.txt`. Por eso **el cliente debe ejecutarse desde la carpeta `Cliente`**.

Si cambias la ubicación de la carpeta `Comunicacion`, debes actualizar esas rutas en ambos archivos. No hay IP, puertos ni variables de entorno.

Los archivos de comunicación ya contienen un ejemplo:

```text
entrada_servidor.txt: hola servidor
salida_servidor.txt:  HOLA SERVIDOR
```

## 6. Ejecución paso a paso

Se necesitan **dos terminales** porque el servidor debe permanecer escuchando mientras el cliente envía el mensaje.

### Terminal 1: servidor (iniciar primero)

```bash
cd "APE 2/APE 2_codigo/Servidor"
python3 servidor.py
```

Debe mostrarse `=== SERVIDOR INICIADO ===` y `Esperando mensajes...`. El servidor queda en espera revisando el archivo de entrada cada segundo. Déjalo abierto.

### Terminal 2: cliente

Desde la raíz del repositorio, en otra terminal:

```bash
cd "APE 2/APE 2_codigo/Cliente"
python3 cliente.py
```

Cuando aparezca `Ingrese un mensaje:`, escribe por ejemplo:

```text
hola sistemas distribuidos
```

El cliente escribirá el mensaje, esperará unos 2 segundos y mostrará la respuesta del servidor.

### Detención

- El cliente termina solo después de mostrar la respuesta.
- Para detener el servidor, vuelve a su terminal y presiona `Ctrl+C`.

> Importante: el servidor ignora un mensaje si es idéntico al último que procesó. Si quieres probar de nuevo el mismo texto, envía primero un mensaje diferente o reinicia el servidor.

## 7. Verificación de resultados

En la terminal del cliente se observa una salida similar a:

```text
=== CLIENTE ===
Ingrese un mensaje: hola sistemas distribuidos
Mensaje enviado al servidor.
Esperando respuesta...
Respuesta del servidor: HOLA SISTEMAS DISTRIBUIDOS
```

En la terminal del servidor se observa el mensaje recibido, su versión en mayúsculas y el aviso de que se escribió la respuesta. También puedes comprobar directamente los archivos:

```bash
cat "APE 2/APE 2_codigo/Comunicacion/entrada_servidor.txt"
cat "APE 2/APE 2_codigo/Comunicacion/salida_servidor.txt"
```

El archivo de salida debe contener el mensaje en mayúsculas.

## 8. Solución de problemas

- **`ModuleNotFoundError` o `python3: command not found`:** instala Python 3 indicado en la sección 2.
- **`FileNotFoundError` en el cliente:** casi siempre ocurre porque ejecutaste `cliente.py` desde una carpeta distinta de `Cliente`. Entra primero a `APE 2/APE 2_codigo/Cliente`.
- **El cliente muestra una respuesta vieja:** el servidor no está en ejecución o no detectó el mensaje. Verifica que la Terminal 1 siga abierta y espera al menos un segundo.
- **El servidor no procesa el mismo mensaje dos veces:** es el comportamiento esperado por el control `ultimo_mensaje`. Cambia el texto o reinicia el servidor.
- **El servidor no muestra nada hasta el primer mensaje:** es normal; está esperando cambios en `entrada_servidor.txt`.

## 9. Cierre y limpieza

Detén el servidor con `Ctrl+C`. No es necesario borrar archivos. Si deseas dejar los archivos de ejemplo originales sin modificar, puedes restaurarlos con:

```bash
git restore -- "APE 2/APE 2_codigo/Comunicacion/entrada_servidor.txt" \
               "APE 2/APE 2_codigo/Comunicacion/salida_servidor.txt"
```

Este comando solo revierte los archivos de ejemplo de esta práctica; no ejecutes otras operaciones Git si tienes cambios propios sin guardar.

## 10. Estructura del proyecto

```text
APE 2/
├── README.md
├── ape_guia  2 distribuidos-signed-signed-firmado .pdf   # Guía oficial de la práctica
└── APE 2_codigo/
    ├── Cliente/
    │   └── cliente.py            # Escribe el mensaje y lee la respuesta
    ├── Servidor/
    │   └── servidor.py           # Vigila la entrada y escribe la salida en mayúsculas
    └── Comunicacion/
        ├── entrada_servidor.txt  # Canal cliente -> servidor
        └── salida_servidor.txt   # Canal servidor -> cliente
```
