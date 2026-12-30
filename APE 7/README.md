# APE 7: Análisis comparativo de algoritmos de sincronización

## 1. Descripción de la actividad

- **Práctica:** APE 007 — Análisis Comparativo de Algoritmos de Sincronización.
- **Objetivo:** comprender y comparar mecanismos de sincronización y exclusión mutua en sistemas distribuidos, explicando conceptos como concurrencia, sección crítica, espera activa y deadlock.
- **Funcionamiento:** es una actividad teórica de investigación y análisis documentada en un informe PDF. Compara los algoritmos de Peterson y Dekker con mecanismos como mutexes, semáforos, monitores, spinlocks y Ricart-Agrawala.
- **Tecnologías utilizadas:** ninguna tecnología de ejecución; el entregable es un documento PDF elaborado en un procesador de texto.

## 2. Requisitos previos

- **Sistema operativo:** cualquiera.
- **Software necesario:** un lector de PDF (Evince, Okular, navegador, etc.).
- **Versiones requeridas:** no aplica.
- **Dependencias:** ninguna.
- **Servicios externos o infraestructura:** ninguno. No contiene código ejecutable.

Instalación opcional del lector en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install evince
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 7"
```

## 4. Preparación del entorno

No requiere preparación. Solo necesita un lector de PDF.

- **Obligatorio:** lector de PDF.
- **Opcional:** procesador de texto si deseas tomar notas o ampliar el análisis.
- **Ya incluido en el sistema:** navegador web para visualizar el PDF.

## 5. Configuración inicial

No hay configuración de red, puertos ni variables de entorno. El documento de la práctica es:

```text
APE 7/APE7_Grupo4.pdf
```

## 6. Ejecución paso a paso

Esta práctica no tiene programas que ejecutar. Para revisarla:

1. Desde la carpeta `APE 7`, abre el informe:

   ```bash
   evince APE7_Grupo4.pdf
   ```

2. Revisa en el documento:
   - definiciones de concurrencia, sección crítica y exclusión mutua;
   - análisis de los algoritmos de Peterson y Dekker;
   - comparación con mutexes, semáforos, monitores, spinlocks y Ricart-Agrawala;
   - respuestas a las preguntas de control, conclusiones, recomendaciones y bibliografía.

## 7. Verificación de resultados

No hay salida de programa. La actividad se considera revisada cuando el lector muestra el informe completo con sus secciones de metodología, análisis, respuestas de control, conclusiones y bibliografía.

## 8. Solución de problemas

- **El PDF no abre:** verifica el nombre exacto `APE7_Grupo4.pdf` y que estés dentro de `APE 7`.
- **No tienes visor:** abre el archivo con el navegador o instala `evince` con el comando de la sección de requisitos.

## 9. Cierre y limpieza

No se crean procesos ni archivos temporales. Cierra el lector de PDF.

## 10. Estructura del proyecto

```text
APE 7/
├── README.md
└── APE7_Grupo4.pdf   # Reporte técnico de la práctica
```
