# APE 11: Simulación de consenso BFT y e-commerce distribuido

## 1. Descripción de la actividad

Esta carpeta contiene el proyecto **ecommerce-distribuido** de la práctica 11. Incluye dos componentes:

1. **Simulación académica de consenso bizantino (BFT)** en `ecommerce-distribuido/backend/ms-ordenes/.../consenso/`: modela nodos honestos y bizantinos, recopila votos, calcula la decisión por mayoría y comprueba la condición `N >= 3f + 1`. Se ejecuta de forma independiente y no altera el flujo de órdenes.
2. **Sistema de comercio electrónico basado en microservicios** (Spring Boot, PostgreSQL, RabbitMQ, React/Vite) como contexto de la práctica: catálogo, órdenes, usuarios, carrito, notificaciones y API Gateway.

- **Objetivo:** demostrar por qué el consenso BFT requiere al menos `3f + 1` nodos para tolerar `f` nodos bizantinos, y aplicar microservicios con mensajería y persistencia independiente.
- **Tecnologías utilizadas:** Java 21, Maven, Spring Boot, Spring Cloud Gateway, Spring AMQP/RabbitMQ, PostgreSQL 16, Flyway, React 18, Vite, Tailwind, Docker (opcional), Python 3 para un script de verificación estática.

El detalle completo del sistema de e-commerce está en
[`ecommerce-distribuido/README.md`](ecommerce-distribuido/README.md).

## 2. Requisitos previos

### Para la simulación BFT (mínimo)

- **Java JDK 21** y **Maven 3.9+** (o el Maven Wrapper `mvnw` incluido en `ms-ordenes`).
- No requiere base de datos, RabbitMQ ni red.

### Para el sistema completo de e-commerce

- **Java JDK 21** y **Maven 3.9+**.
- **Node.js 20.19+ o 22+** y **npm**.
- **PostgreSQL 16** (servicio local en el puerto que configures; el `.env.example` usa `5433`).
- **RabbitMQ 3.13** (local o contenedor Docker) con intercambio/colas definidos en `infrastructure/rabbitmq/definitions.json`.
- **Docker** (opcional, para `ms-carrito` y para levantar RabbitMQ).
- **curl**, **jq** y **file** para el script de carga de productos (requiere además `bash`; ImageMagick es opcional).
- **Versiones requeridas:** las indicadas; no uses Java 17 ni Node anterior a 20.

Instalación base en Linux Mint/Ubuntu:

```bash
sudo apt update
sudo apt install openjdk-21-jdk maven nodejs npm postgresql postgresql-client curl jq file
java -version
mvn -version
node --version
npm --version
```

Si `node --version` muestra una versión menor a 20.19, instala Node 20 LTS (por ejemplo con `nvm` o desde NodeSource) antes de ejecutar el frontend.

Instalación opcional de Docker:

```bash
sudo apt update
sudo apt install docker.io docker-compose-plugin
sudo systemctl enable --now docker
```

## 3. Descarga del proyecto

```bash
git clone https://github.com/Carlosjosu/6to-Ciclo-Sistemas-distribuidos.git
cd 6to-Ciclo-Sistemas-distribuidos
cd "APE 11/ecommerce-distribuido"
```

## 4. Preparación del entorno

### 4.1 Simulación BFT

Solo necesitas JDK 21 y Maven. El proyecto `ms-ordenes` incluye `mvnw` y `mvnw.cmd`, que descargan Maven automáticamente si es necesario.

### 4.2 E-commerce

1. **Variables de entorno:** copia el archivo de ejemplo y defínelo con valores locales:

   ```bash
   cp .env.example .env
   ```

   Edita `.env` y cambia al menos las contraseñas si no son de demostración. El archivo `.env` no se sube a Git. Variables relevantes:

   | Variable | Uso | Valor de ejemplo |
   |---|---|---|
   | `POSTGRES_USER` / `POSTGRES_PASSWORD` | Usuario y contraseña de PostgreSQL | `ecommerce` / valor local |
   | `DB_HOST` / `DB_PORT` | Host y puerto de PostgreSQL | `localhost` / `5432` o `5433` |
   | `RABBITMQ_HOST` / `RABBITMQ_PORT` | Conexión a RabbitMQ | `localhost` / `5672` |
   | `RABBITMQ_USER` / `RABBITMQ_PASSWORD` | Credenciales de RabbitMQ | `ecommerce` / valor local |
   | `CATALOGO_URL`, `ORDENES_URL`, `CARRITO_URL`, `USUARIOS_URL`, `NOTIFICACIONES_URL` | URLs usadas por el API Gateway | `http://localhost:8081`, etc. |
   | `CORS_ALLOWED_ORIGINS` | Orígenes permitidos | `http://localhost:5173` |
   | `VITE_API_URL` | URL que usa el frontend | `http://localhost:8080` |
   | `SMTP_HOST` / `SMTP_PORT` | Correo para notificaciones (opcional) | `localhost` / `1025` |

2. **Importante:** Spring Boot y las aplicaciones no leen `.env` automáticamente. Antes de arrancar cada servicio, exporta las variables en la terminal:

   ```bash
   set -a
   source .env
   set +a
   ```

   Si tu `DB_PORT` es `5433`, debes exportarlo; los `application.yml` de varios servicios usan `5432` por defecto. Alternativamente, usa `5432` en PostgreSQL.

3. **PostgreSQL:** crea el rol y las bases. Con PostgreSQL activo:

   ```bash
   sudo -u postgres psql
   ```

   Dentro de `psql`, sustituye la contraseña por una local y ejecuta:

   ```sql
   CREATE ROLE ecommerce LOGIN PASSWORD 'cambia_esta_clave';
   ```

   Luego, desde otra terminal con el archivo SQL del repositorio:

   ```bash
   psql -h localhost -p "$DB_PORT" -U ecommerce -d postgres -f infrastructure/postgres/crear_bases.sql
   ```

   El script crea `catalogo_db`, `ordenes_db`, `carrito_db`, `usuarios_db` y `notificaciones_db` con propietario `ecommerce`. Si usas el puerto por defecto, exporta antes `DB_PORT=5432`.

4. **RabbitMQ:** puedes levantarlo con Docker (sin guardar credenciales en el repositorio). Ejemplo con las variables de `.env` exportadas:

   ```bash
   export RABBITMQ_USER RABBITMQ_PASSWORD
   docker run -d --name rabbitmq-ecommerce \
     -p 5672:5672 -p 15672:15672 \
     -e RABBITMQ_DEFAULT_USER="$RABBITMQ_USER" \
     -e RABBITMQ_DEFAULT_PASS="$RABBITMQ_PASSWORD" \
     rabbitmq:3.13-management
   ```

   Luego importa la topología desde el panel `http://localhost:15672` (*Overview → Import definitions*) usando `infrastructure/rabbitmq/definitions.json`, o declara el exchange `ecommerce.events` y las colas/bindings equivalentes. El README del proyecto también permite instalar RabbitMQ local.

5. **Frontend:** instala dependencias con:

   ```bash
   cd frontend
   npm install
   cd ..
   ```

## 5. Configuración inicial

- Revisa las URLs y puertos de `backend/*/src/main/resources/application.yml` si cambias los puertos por defecto:
  - `api-gateway`: 8080
  - `ms-catalogo`: 8081
  - `ms-ordenes`: 8082
  - `ms-carrito`: 8083
  - `ms-notificaciones`: 8084
  - `ms-usuarios`: 8085
  - `frontend`: 5173
- `api-gateway` solo permite por CORS el origen configurado (por defecto `http://localhost:5173`). Abre siempre esa URL.
- Los servicios toman las credenciales de PostgreSQL y RabbitMQ desde variables de entorno (secciones anteriores). No escribas contraseñas reales en archivos versionados.
- `ms-usuarios` crea al iniciar la cuenta `admin@unl.edu.ec` con contraseña inicial `admin` si no existe; cámbiala en entornos reales. Los correos deben terminar en `@unl.edu.ec`.
- `ms-carrito` se ejecuta con su propio `docker-compose.yml` en `backend/ms-carrito/` y exige `POSTGRES_PASSWORD` en el entorno; usa su propia base en el contenedor `carrito-db`.

## 6. Ejecución paso a paso

### 6.1 Ejecutar la simulación BFT (independiente)

Desde `backend/ms-ordenes`:

```bash
cd backend/ms-ordenes
bash ./mvnw compile -DskipTests
bash ./mvnw exec:java \
  -Dexec.mainClass="com.ecommerce.ordenes.consenso.BFTTestAudit" \
  -Dexec.classpathScope=compile \
  -Dmaven.test.skip=true
```

Si tienes Maven instalado, puedes reemplazar `bash ./mvnw` por `mvn`. En Windows PowerShell usa `.\mvnw.cmd` en lugar de `bash ./mvnw`.

Para ver solo el escenario de la Parte 3:

```bash
bash ./mvnw exec:java \
  -Dexec.mainClass="com.ecommerce.ordenes.consenso.BFTTestAudit" \
  -Dexec.classpathScope=compile \
  -Dmaven.test.skip=true |
  sed -n '/ESCENARIO: Parte 3 Escenario D/,/^$/p'
```

**Resultados esperados (según el código y la documentación del proyecto):**

| Escenario | N | f | Votos honestos (SI/NO) | `N >= 3f + 1` | Consenso |
|---|---:|---:|---:|---|---|
| Parte 2 - Consenso simple | 4 | 0 | 4/0 | Cumple | Aprobado |
| Parte 4 - Escenario B | 4 | 1 | 3/0 | Cumple | Aprobado |
| Parte 4 - Escenario C | 4 | 2 | 1/1 | No cumple | Rechazado |
| Parte 3 - Escenario D | 7 | 2 | 5/2 | Cumple | Aprobado |

### 6.2 Ejecutar el sistema de e-commerce completo

Desde `APE 11/ecommerce-distribuido`, con PostgreSQL y RabbitMQ activos y las variables exportadas (`set -a; source .env; set +a`):

**Orden de arranque** (cada servicio en su propia terminal, dejando la anterior abierta):

```bash
# Terminal 1: catálogo
cd backend/ms-catalogo
mvn spring-boot:run
```

```bash
# Terminal 2: órdenes
cd backend/ms-ordenes
mvn spring-boot:run
```

```bash
# Terminal 3: usuarios
cd backend/ms-usuarios
mvn spring-boot:run
```

```bash
# Terminal 4: carrito (con Docker Compose)
cd backend/ms-carrito
export POSTGRES_PASSWORD='una-clave-local'
docker compose up --build
```

```bash
# Terminal 5: API Gateway
cd backend/api-gateway
mvn spring-boot:run
```

```bash
# Terminal 6: frontend
cd frontend
npm run dev
```

Espera a que cada servicio muestre que inició antes de lanzar el siguiente. El frontend debe abrirse en <http://localhost:5173>.

Opcionalmente, `ms-notificaciones` se puede iniciar en su propia terminal con `mvn spring-boot:run` si deseas probar la cola de notificaciones (requiere `notificaciones_db` y, si se usa correo, un SMTP local como MailHog en el puerto 1025).

**Cargar datos de demostración:**

```bash
bash infrastructure/seed/cargar-productos.sh
```

El script es idempotente y usa el API Gateway en `http://localhost:8080`. Para reemplazar imágenes usa `--reimagenes`; las imágenes locales opcionales van en `infrastructure/seed/imagenes/` con nombre `<SKU>.jpg|.png|.webp`.

**Detención:** en cada terminal de servicio usa `Ctrl+C`. Para `ms-carrito`, ejecuta `docker compose down` dentro de `backend/ms-carrito`. Si levantaste RabbitMQ con Docker: `docker stop rabbitmq-ecommerce`.

## 7. Verificación de resultados

### BFT

La salida debe listar los cuatro escenarios con `Votos honestos`, `Condicion` (`N >= 3f + 1`) y `Consenso`. Se cumple la condición en los escenarios con N=4/f=0, N=4/f=1 y N=7/f=2; no se cumple en N=4/f=2, que resulta `Rechazado`.

### E-commerce

- Comprueba la salud de los servicios:

  ```bash
  curl http://localhost:8080/actuator/health   # api-gateway
  curl http://localhost:8081/actuator/health   # ms-catalogo
  curl http://localhost:8082/actuator/health   # ms-ordenes
  curl http://localhost:8083/api/carrito/health
  curl http://localhost:8085/actuator/health   # ms-usuarios
  ```

- Pruebas del backend (desde cada carpeta de servicio):

  ```bash
  mvn test
  ```

- Compilación del frontend:

  ```bash
  cd frontend
  npm run build
  ```

- Prueba de flujo en <http://localhost:5173>: inicia sesión con `admin@unl.edu.ec` / `admin` (cuenta de demostración inicial), explora el catálogo tras cargar el seed, agrega productos al carrito, aplica `SELL12` y confirma una orden. Si necesitas una cuenta nueva, regístrala con un correo `@unl.edu.ec` y contraseña de 8 a 64 caracteres.

- El script estático `scripts/check-project.py` puede ejecutarse con `python3 scripts/check-project.py`, pero **está desactualizado** frente al repositorio actual: exige que no existan Dockerfiles ni compose y que los README de `ms-usuarios` y `ms-notificaciones` existan, por lo que puede fallar aunque el proyecto funcione. No lo uses como única verificación.

## 8. Solución de problemas

- **`mvn: command not found`:** instala Maven o usa `bash ./mvnw` dentro de `ms-ordenes`.
- **Java distinto de 21:** verifica `java -version` y configura `JAVA_HOME` con JDK 21 antes de `mvn spring-boot:run`.
- **`Connection refused` a PostgreSQL:** verifica que el servicio esté activo (`sudo systemctl status postgresql`), que `DB_HOST`/`DB_PORT` coincidan con tu instalación y que hayas exportado `.env`. Si usas el puerto 5433, expórtalo o cámbialo en `application.yml`/`.env`.
- **`FATAL: database ... does not exist`:** ejecuta `infrastructure/postgres/crear_bases.sql` con el rol `ecommerce` y revisa que las cinco bases existan (`sudo -u postgres psql -c '\l'`).
- **`ACCESS_REFUSED` en RabbitMQ:** el usuario/clave de `.env` no coincide con el broker o no importaste `definitions.json`. Verifica en `http://localhost:15672` que existan el exchange `ecommerce.events` y las colas.
- **`Port 8080 already in use`:** detén el proceso que ocupa el puerto (`ss -ltnp | grep 8080`) o cambia el puerto en `application.yml`. No ejecutes dos servicios en el mismo puerto.
- **CORS bloqueado en el navegador:** abre exactamente `http://localhost:5173` o agrega tu origen a `CORS_ALLOWED_ORIGINS`/`CORS_ALLOWED_ORIGIN` y reinicia el gateway.
- **`npm run dev` falla por versión de Node:** actualiza a Node 20.19+ o 22+.
- **`ms-carrito` no arranca con Compose:** falta definir `POSTGRES_PASSWORD` en la terminal; el compose se niega a iniciar sin esa variable.
- **`scripts/check-project.py` falla:** es una verificación obsoleta del estado anterior del proyecto; no borres Dockerfiles ni archivos para hacerla pasar.

## 9. Cierre y limpieza

- Detén cada microservicio con `Ctrl+C` en su terminal.
- Detén `ms-carrito` con `docker compose down` desde `backend/ms-carrito` (no uses `-v` si quieres conservar los datos).
- Si usaste RabbitMQ en Docker: `docker stop rabbitmq-ecommerce` y, si quieres eliminarlo, `docker rm rabbitmq-ecommerce`.
- Detén el frontend con `Ctrl+C`.
- No es necesario eliminar `target/`, `node_modules/` ni archivos generados para cerrar la práctica; están excluidos por `.gitignore`. No borres el archivo `.env` si quieres conservar tu configuración local, y nunca lo agregues a Git.

## 10. Estructura del proyecto

```text
APE 11/
├── README.md                         # Este documento
└── ecommerce-distribuido/
    ├── README.md                     # Documentación detallada del e-commerce
    ├── .env.example                  # Variables de entorno de ejemplo
    ├── backend/
    │   ├── api-gateway/              # Spring Cloud Gateway (puerto 8080)
    │   ├── ms-catalogo/              # Catálogo y stock (8081, PostgreSQL + Flyway)
    │   ├── ms-ordenes/               # Órdenes + simulación BFT (8082)
    │   │   └── src/main/java/com/ecommerce/ordenes/consenso/
    │   │       ├── NodoConsenso.java
    │   │       ├── ConsensusCoordinator.java
    │   │       └── BFTTestAudit.java # Ejecutable de los escenarios BFT
    │   ├── ms-carrito/               # Carrito (8083, Docker Compose propio)
    │   ├── ms-usuarios/              # Registro y login (8085)
    │   └── ms-notificaciones/        # Notificaciones (8084, opcional)
    ├── frontend/                     # React 18 + Vite (5173)
    ├── infrastructure/
    │   ├── postgres/crear_bases.sql  # Crea las cinco bases
    │   ├── rabbitmq/definitions.json # Exchange y colas
    │   └── seed/cargar-productos.sh  # Carga productos de demostración
    ├── docs/                         # Arquitectura, API y verificación
    └── scripts/                      # Scripts de PowerShell y verificación estática
```
