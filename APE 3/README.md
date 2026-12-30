# APE 3: Sincronización de procesos con Spring Boot y React

## 1. Descripción de la actividad

- **Práctica:** APE 3 — Sincronización de procesos mediante semáforos, mutex y monitores.
- **Objetivo:** visualizar y comparar mecanismos de sincronización en cinco ejercicios clásicos: estacionamiento, cajero compartido, productor-consumidor, puente y centro de impresión.
- **Funcionamiento:** el backend Spring Boot implementa cada ejercicio como una simulación concurrente con hilos de Java y expone los resultados en una API REST. El frontend React/Vite permite ejecutar las simulaciones desde el navegador y mostrar la bitácora, las métricas y si la ejecución cumple las propiedades esperadas (`verified`).
- **Tecnologías utilizadas:** Java 21, Spring Boot 3.3.5, Maven, React 18, Vite 5, Node.js/npm. No requiere base de datos.

## 2. Requisitos previos

- **Sistema operativo:** Linux Mint o Ubuntu como referencia; también Windows/macOS.
- **Software necesario:**
  - Git (opcional si descargas ZIP).
  - Java JDK 21.
  - Maven 3.9 o superior.
  - Node.js 20 LTS o superior.
  - npm (incluido con Node.js).
- **Dependencias:** se descargan automáticamente con Maven y `npm ci`.
- **Servicios externos o infraestructura:** ninguno. Backend y frontend corren en local.
- **Puertos libres:** `8080` (backend) y `5173` (frontend).

Instalación en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install git openjdk-21-jdk maven nodejs npm
java -version
mvn -version
node --version
npm --version
```

Si Node.js instalado por el sistema es anterior a 20, instala Node 20 LTS (por ejemplo mediante NodeSource o `nvm`) antes de continuar. En Windows descarga JDK 21, Maven y Node 20 LTS desde sus sitios oficiales y verifica las versiones con los mismos comandos.

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 3"
```

## 4. Preparación del entorno

- **Obligatorio:** JDK 21, Maven, Node.js 20+ y npm.
- **Opcional:** Git; navegador web; `curl` para probar la API (suele venir instalado).
- **Ya incluido en el proyecto:** `backend/pom.xml`, `frontend/package.json` y `frontend/package-lock.json`.
- **Servicios que deben estar activos:** ninguno externo. Deben estar activos los dos procesos locales (backend y frontend).

Instala las dependencias del frontend con las versiones exactas del lockfile:

```bash
cd frontend
npm ci
cd ..
```

La primera ejecución de Maven descargará las dependencias de Spring Boot; necesitas conexión a Internet en ese momento.

## 5. Configuración inicial

- **Backend:** puerto `8080` definido en `backend/src/main/resources/application.yml` (`server.port`). Si está ocupado, cámbialo allí y actualiza el proxy del frontend.
- **Frontend:** puerto `5173` y proxy `/api -> http://localhost:8080` definidos en `frontend/vite.config.js`. Si cambias el puerto del backend, edita también ese proxy.
- No hay IP remotas, credenciales ni variables de entorno obligatorias. Para acceder desde otra máquina tendrías que exponer Vite y configurar el proxy/host, pero la práctica está pensada para ejecutarse en local.

## 6. Ejecución paso a paso

La aplicación requiere **dos procesos simultáneos**: backend y frontend.

### Terminal 1: backend (iniciar primero)

Desde `APE 3`:

```bash
cd backend
mvn spring-boot:run
```

Espera hasta ver que Spring Boot inició en el puerto 8080. Déjalo abierto. Opcionalmente, antes de arrancarlo puedes ejecutar las pruebas con `mvn test`.

### Terminal 2: frontend

Desde `APE 3`, en otra terminal:

```bash
cd frontend
npm run dev
```

Abre <http://localhost:5173> en el navegador. El frontend envía las solicitudes `/api` al backend mediante el proxy de Vite, por lo que ambos procesos deben seguir activos.

### Uso de la interfaz

En la página aparecen los cinco ejercicios (Estacionamiento, Cajero, Productor-Consumidor, Puente y Centro de impresión). Ajusta los parámetros si quieres y ejecuta cada simulación; la interfaz muestra la bitácora y las métricas devueltas por el backend.

### Detención

Presiona `Ctrl+C` en la terminal del frontend y luego en la del backend. Si el backend quedó en segundo plano, verifica con `ss -ltnp | grep 8080`.

## 7. Verificación de resultados

### Pruebas automáticas y compilación

```bash
cd backend
mvn test
```

```bash
cd frontend
npm run build
```

Las pruebas del backend comprueban que los cinco endpoints están disponibles y que las simulaciones cumplen sus propiedades (por ejemplo, que el estacionamiento no supera la capacidad con semáforo de 4 y que el productor-consumidor consume todo).

### Endpoints de la API

Con el backend activo puedes consultar cada ejercicio con `curl`:

**Ejercicio 1 — Estacionamiento (semáforo contador):**

```bash
curl "http://localhost:8080/api/ejercicios/1/estacionamiento?vehiculos=10&permisosSemaforo=4&estadiaMs=20"
```

Escenarios: `permisosSemaforo=4` respeta la capacidad de cuatro vehículos; `permisosSemaforo=1` permite uno a la vez; `permisosSemaforo=10` permite observar la violación de la capacidad física (`verified=false`).

**Ejercicio 2 — Cajero automático compartido (exclusión mutua):**

```bash
curl "http://localhost:8080/api/ejercicios/2/cajero?saldoInicial=1000&retiroProceso1=300&retiroProceso2=250&depositoProceso3=200&usarMutex=true&repeticiones=50"
```

Con `usarMutex=true` el saldo esperado se conserva; con `usarMutex=false` se observa la condición de carrera.

**Ejercicio 3 — Productor-Consumidor:**

```bash
curl "http://localhost:8080/api/ejercicios/3/productor-consumidor?espacios=5&elementos=0"
```

Respeta la capacidad del almacén y consume todas las piezas. Con `espacios=0` detecta el bloqueo sin quedarse colgado.

**Ejercicio 4 — Puente (lock + condition):**

```bash
curl "http://localhost:8080/api/ejercicios/4/puente?vehiculosNorte=6&vehiculosSur=6&cruceMs=40&llegadaMs=10&justo=true&limiteConsecutivos=3&control=true"
```

Los parámetros `justo`, `limiteConsecutivos` y `control` permiten comparar el paso justo entre sentidos frente a otros escenarios de sincronización.

**Ejercicio 5 — Centro de impresión (semáforos de orden):**

```bash
curl "http://localhost:8080/api/ejercicios/5/impresion?documentos=3&omitir=NINGUNO&timeoutMs=250&trabajoMs=20"
```

`omitir` acepta `NINGUNO`, `REVISION`, `IMPRESION` o `DISENO`. Con `NINGUNO` se completa el relevo; los demás valores omiten una señal entre etapas y permiten observar el bloqueo controlado por timeout. Ejemplo:

```bash
curl "http://localhost:8080/api/ejercicios/5/impresion?documentos=3&omitir=REVISION&timeoutMs=250&trabajoMs=20"
```

Cada respuesta es un JSON con la bitácora, las métricas y el campo `verified`. En la interfaz los resultados deben ser coherentes con estos valores.

## 8. Solución de problemas

- **`mvn: command not found` o versión de Java incorrecta:** instala Maven y JDK 21; ejecuta `mvn -version` y confirma que usa Java 21. Si tienes varias versiones, define `JAVA_HOME`:

  ```bash
  export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
  ```

  Ajusta la ruta según tu instalación (`update-alternatives --list java`).
- **`npm ci` falla:** verifica que exista `frontend/package-lock.json` y que tu versión de Node sea 20 o superior. No borres el lockfile.
- **`Port 8080 was already in use`:** otro proceso usa el puerto. Identifícalo con `ss -ltnp | grep 8080`, detenlo, o cambia `server.port` y el proxy de Vite.
- **El frontend no conecta con el backend:** confirma que el backend esté activo y que `vite.config.js` apunte a `http://localhost:8080`. La página debe abrirse desde `http://localhost:5173`, no abriendo `index.html` directamente.
- **Error de compilación por versión de Java:** el `pom.xml` exige Java 21 (`<java.version>21</java.version>`).
- **Sin conexión a Internet en la primera ejecución:** Maven y npm no podrán descargar dependencias. Repite cuando tengas red.

## 9. Cierre y limpieza

Detén frontend y backend con `Ctrl+C`. No es necesario borrar `node_modules/` ni `target/`; están excluidos por `.gitignore`. Para liberar espacio puedes eliminarlos manualmente, pero tendrías que reinstalar dependencias (`npm ci` y compilar con Maven) la próxima vez. No elimines `frontend/package-lock.json`.

## 10. Estructura del proyecto

```text
APE 3/
├── README.md
├── .gitignore
├── .vscode/settings.json
├── backend/
│   ├── pom.xml                         # Spring Boot 3.3.5 y Java 21
│   └── src/
│       ├── main/java/ec/edu/unl/sd/practica3/
│       │   ├── Practica3Application.java
│       │   ├── api/EjerciciosController.java   # Endpoints /api/ejercicios/...
│       │   ├── estacionamiento/ParkingService.java
│       │   ├── cajero/BankService.java
│       │   ├── productorconsumidor/ProducerConsumerService.java
│       │   ├── puente/BridgeService.java
│       │   ├── impresion/PrintCenterService.java
│       │   └── common/                 # Simulación, eventos y resultados
│       ├── main/resources/application.yml
│       └── test/.../EjerciciosTest.java
└── frontend/
    ├── package.json
    ├── package-lock.json
    ├── vite.config.js                  # Puerto 5173 y proxy /api -> 8080
    ├── index.html
    └── src/
        ├── App.jsx
        ├── exercises.js                # Catálogo de los cinco ejercicios
        ├── main.jsx
        └── styles.css
```
