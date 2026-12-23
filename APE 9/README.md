# APE 9: Implementación de algoritmos de exclusión mutua

Esta carpeta contiene el informe y el programa de la Práctica 9 de Sistemas
Distribuidos. El programa simula la coordinación del acceso a una sección
crítica entre tres nodos mediante procesos y colas de mensajes.

## Contenido

- `APE9.pdf`: guía y reporte con el procedimiento, el análisis y los resultados
  del experimento de inanición. La guía indica que se deben agregar las
  capturas originales de consola en los espacios de evidencia.
- `algoritmos_exclusion.py`: programa interactivo que implementa:
  1. **Servidor centralizado:** un proceso coordinador concede el acceso a la
     sección crítica a cada nodo y recibe su aviso de liberación.
  2. **Ricart-Agrawala:** tres nodos intercambian solicitudes y respuestas;
     las marcas de tiempo lógicas y el identificador del nodo ordenan las
     solicitudes concurrentes.
  3. **Anillo de token:** el permiso circula entre los tres nodos mediante un
     token.
  4. **Experimento de inanición:** el token sigue circulando mientras los
     nodos realizan solicitudes con distinta frecuencia; al final se resumen
     los accesos y los tiempos de espera.

## Requisitos

- Python 3.8 o posterior.
- No requiere instalar paquetes externos; utiliza módulos de la biblioteca
  estándar de Python.

## Ejecución

Desde la raíz del repositorio, ejecuta:

```bash
python3 "APE 9/algoritmos_exclusion.py"
```

En Windows también puedes usar:

```powershell
python "APE 9/algoritmos_exclusion.py"
```

También puedes cambiar primero a esta carpeta y ejecutar el archivo por su
nombre:

```bash
cd "APE 9"
python3 algoritmos_exclusion.py
```

El programa mostrará un menú. Escribe `1`, `2`, `3` o `4` para ejecutar la
simulación correspondiente y espera a que los procesos terminen. Las opciones
1 a 4 son independientes; ejecútalas por separado. Las pausas y el orden de
los mensajes varían entre ejecuciones porque se usan retardos aleatorios.

## Notas

- Ejecuta una opción a la vez en una terminal.
- Para detener una ejecución que no finalice, usa `Ctrl+C`.
- La opción 4 registra los accesos y calcula tiempos de espera para ilustrar la
  circulación del token; sus mediciones varían en cada ejecución.
