# APE 9: Implementación de algoritmos de exclusión mutua

Esta carpeta contiene el informe y el programa de la Práctica 9 de Sistemas
Distribuidos. El programa simula la coordinación del acceso a una sección
crítica entre tres nodos mediante procesos y colas de mensajes.

## Contenido

- `APE9.pdf`: guía e informe de la práctica, con el procedimiento, observaciones
  y evidencias del trabajo.
- `algoritmos_exclusion.py`: programa interactivo que implementa:
  1. Servidor centralizado.
  2. Ricart-Agrawala, con marcas de tiempo lógicas.
  3. Anillo de token.
  4. Experimento de inanición en el anillo de token, con resumen de accesos y
     tiempos de espera.

## Requisitos

- Python 3.8 o posterior.
- No requiere instalar paquetes externos; utiliza módulos de la biblioteca
  estándar de Python.

## Ejecución

Desde esta carpeta, ejecuta:

```bash
python3 algoritmos_exclusion.py
```

En Windows también puedes usar:

```powershell
python algoritmos_exclusion.py
```

El programa mostrará un menú. Escribe `1`, `2`, `3` o `4` para ejecutar la
simulación correspondiente y espera a que los procesos terminen. Las pausas y
el orden de los mensajes varían entre ejecuciones porque se usan retardos
aleatorios.

## Notas

- Ejecuta una opción a la vez en una terminal.
- Para detener una ejecución que no finalice, usa `Ctrl+C`.
- La opción 4 registra los accesos y calcula tiempos de espera para ilustrar la
  circulación del token; sus mediciones varían en cada ejecución.
