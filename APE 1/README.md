# APE 1: Análisis colaborativo de arquitecturas distribuidas

## 1. Descripción de la actividad

- **Práctica:** APE 001 — Análisis Colaborativo de las Arquitecturas Principales en un Sistema Distribuido.
- **Objetivo:** analizar de forma colaborativa las arquitecturas fundamentales de los sistemas distribuidos (cliente-servidor, peer-to-peer, multicapa y microservicios), identificando sus características, ventajas, desventajas y casos de uso.
- **Funcionamiento:** es una actividad teórica de trabajo en equipo. Los estudiantes leen la guía, completan una matriz comparativa y diseñan el diagrama de un caso de estudio justificando la arquitectura elegida.
- **Tecnologías utilizadas:** no se utiliza código ni software de desarrollo; únicamente la guía PDF y un lector de documentos.

## 2. Requisitos previos

- Sistema operativo: cualquiera (Linux Mint, Ubuntu, Windows o macOS).
- Software necesario: un lector de PDF (por ejemplo, Evince, Okular o el visor del navegador).
- Versiones requeridas: no aplica.
- Dependencias: ninguna.
- Servicios externos o infraestructura: ninguna. No se requiere red ni ejecución de programas.

Instalación opcional del lector en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install evince
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 1"
```

## 4. Preparación del entorno

No requiere preparación de entorno de ejecución. Solo se necesita poder abrir archivos PDF.

- **Obligatorio:** un lector de PDF.
- **Opcional:** un editor de texto o herramienta de diagramas para elaborar el caso de estudio solicitado por la guía.
- **Ya incluido en el sistema:** el navegador web puede abrir el PDF sin instalar nada.

## 5. Configuración inicial

No existe configuración de red, puertos, rutas ni variables de entorno. El único archivo de la práctica es la guía:

```text
APE 1/ape_guia  1 distribuidos-signed-signed-firmado.docx.pdf
```

## 6. Ejecución paso a paso

Esta actividad no tiene programas que ejecutar. El procedimiento es de lectura y elaboración:

1. Desde la carpeta `APE 1`, abre la guía con un lector de PDF:

   ```bash
   evince "ape_guia  1 distribuidos-signed-signed-firmado.docx.pdf"
   ```

   Si no tienes Evince, también puedes abrir el archivo desde el gestor de archivos o el navegador.

2. Lee los objetivos, materiales y actividades indicadas en la guía.
3. Desarrolla el análisis comparativo y el caso de estudio según lo solicitado por el docente.
4. Si la entrega es un informe, redáctalo en el formato que indique la guía.

## 7. Verificación de resultados

No hay salida de programa que verificar. Se considera completada cuando:

- se identificaron las características de cliente-servidor, P2P, multicapa y microservicios;
- se compararon ventajas, desventajas, escalabilidad y tolerancia a fallos;
- se diseñó el caso de estudio con la justificación técnica de la arquitectura elegida.

## 8. Solución de problemas

- **El PDF no abre:** verifica que hayas escrito el nombre exacto con los dos espacios entre `ape_guia` y `1`. Usa comillas o autocompletado con `Tab`.
- **No hay visor instalado:** abre el archivo desde el navegador o instala `evince` con el comando de la sección de requisitos.

## 9. Cierre y limpieza

No se inician procesos ni se generan archivos temporales. Basta con cerrar el lector de PDF.

## 10. Estructura del proyecto

```text
APE 1/
├── README.md
└── ape_guia  1 distribuidos-signed-signed-firmado.docx.pdf   # Guía oficial de la práctica
```
