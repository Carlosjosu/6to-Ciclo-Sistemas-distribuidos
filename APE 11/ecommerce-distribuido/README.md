# E-commerce Distribuido
## Sistemas Distribuidos, UNL

Tienda en línea construida con microservicios independientes.  
Los servicios se comunican por REST y mediante eventos con RabbitMQ.  
El frontend consume únicamente el API Gateway.

## Práctica 11: simulación de consenso BFT

Esta copia incluye una simulación académica de consenso BFT en
`backend/ms-ordenes/src/main/java/com/ecommerce/ordenes/consenso/`. No forma
parte del flujo de creación de órdenes: se ejecuta de manera independiente
para demostrar el intercambio de votos entre nodos.

`NodoConsenso` modela nodos honestos, que votan `SI`, y nodos bizantinos, que
envían votos distintos según la paridad del nodo destinatario.
`ConsensusCoordinator` recopila esos votos, calcula la decisión local por
mayoría y cuenta las decisiones de los nodos honestos. `BFTTestAudit` ejecuta
los escenarios de la práctica y muestra si se cumple `N >= 3f + 1`, donde `N`
es el total de nodos y `f` la cantidad de nodos bizantinos.

### Ejecutar los escenarios

Desde `backend/ms-ordenes/` (puedes usar `mvn` o el wrapper `./mvnw` incluido;
en Windows `.\mvnw.cmd`):

```bash
mvn compile -DskipTests
mvn exec:java \
  -Dexec.mainClass="com.ecommerce.ordenes.consenso.BFTTestAudit" \
  -Dexec.classpathScope=compile \
  -Dmaven.test.skip=true
```

Con el wrapper:

```bash
bash ./mvnw compile -DskipTests
bash ./mvnw exec:java \
  -Dexec.mainClass="com.ecommerce.ordenes.consenso.BFTTestAudit" \
  -Dexec.classpathScope=compile \
  -Dmaven.test.skip=true
```

La ejecución muestra estos resultados:

| Escenario | N | f | Votos honestos (SI/NO) | `N >= 3f + 1` | Consenso |
|---|---:|---:|---:|---|---|
| Parte 2 - Consenso simple | 4 | 0 | 4/0 | Cumple | Aprobado |
| Parte 4 - Escenario B | 4 | 1 | 3/0 | Cumple | Aprobado |
| Parte 4 - Escenario C | 4 | 2 | 1/1 | No cumple | Rechazado |
| Parte 3 - Escenario D | 7 | 2 | 5/0 | Cumple | Aprobado |

### Comandos para las evidencias

Desde `backend/ms-ordenes/`, extraiga el escenario de la Parte 3:

```bash
mvn exec:java \
  -Dexec.mainClass="com.ecommerce.ordenes.consenso.BFTTestAudit" \
  -Dexec.classpathScope=compile \
  -Dmaven.test.skip=true |
  sed -n '/ESCENARIO: Parte 3 Escenario D/,/^$/p'
```

Para comparar los resultados de todos los escenarios de la Parte 4:

```bash
mvn exec:java \
  -Dexec.mainClass="com.ecommerce.ordenes.consenso.BFTTestAudit" \
  -Dexec.classpathScope=compile \
  -Dmaven.test.skip=true |
  grep -E "ESCENARIO|Votos honestos|Condicion|Consenso"
```

## Arquitectura

| Servicio | Puerto | Base de datos | Responsabilidad |
|---|---:|---|---|
| api-gateway | 8080 | — | Enrutamiento y único emisor de CORS |
| ms-catalogo | 8081 | `catalogo_db` | Productos, categorías, stock, imágenes y validación |
| ms-ordenes | 8082 | `ordenes_db` | Órdenes, promoción SELL12 e historial |
| ms-carrito | 8083 | `carrito_db` | Carrito por usuario; se ejecuta con Docker |
| ms-notificaciones | 8084 | `notificaciones_db` | Pendiente de integrar: correo por MailHog y WebSocket |
| ms-usuarios | 8085 | `usuarios_db` | Registro y login con BCrypt; correos `@unl.edu.ec` |
| frontend | 5173 | — | React 18 + Vite |

Cada servicio mantiene su propia base PostgreSQL. La configuración detallada se
encuentra en [docs/arquitectura](./docs/arquitectura/arquitectura-general.md).

## Flujo de compra

1. El usuario inicia sesión.
2. Explora el catálogo por categorías.
3. Consulta el detalle del producto.
4. Agrega productos al carrito y aplica `SELL12` (12%); el descuento también se calcula en el servidor.
5. Revisa la factura.
6. El frontend envía `POST /ordenes`.
7. Órdenes valida cada producto contra Catálogo por REST:
   `POST /api/catalogo/productos/{id}/validar`.
8. Órdenes publica `orden.creada` en el exchange `ecommerce.events`.
9. Catálogo descuenta stock de forma todo-o-nada y publica `stock.descontado` o `stock.insuficiente`.
10. Órdenes cambia la orden a `CONFIRMADA` o `CANCELADA`, con el motivo cuando corresponde.
11. El usuario consulta “Mis órdenes”.

## Mensajería

RabbitMQ usa el exchange topic `ecommerce.events` y estas colas:

- `catalogo.orden-creada`
- `ordenes.stock-eventos`
- `notificaciones.stock-eventos`

Los bindings y routing keys están en
[infrastructure/rabbitmq/definitions.json](./infrastructure/rabbitmq/definitions.json).

## Requisitos

- Java 21
- Maven 3.9+
- Node.js 20.19+ o 22+ y npm
- PostgreSQL 16
- RabbitMQ 3.13 (puede ejecutarse con Docker)
- `jq` y `curl` para el seed

## Puesta en marcha en Linux/macOS

Desde `ecommerce-distribuido/`:

1. Copie `.env.example` a `.env` y ajuste `POSTGRES_PASSWORD`,
   `DB_PORT`, `RABBITMQ_PASSWORD` y las URLs si cambia puertos. El archivo
   `.env` no se sube. **Las aplicaciones Spring Boot no leen `.env`
   automáticamente**: antes de arrancar cada servicio expórtelo en la terminal:

   ```bash
   cp .env.example .env
   # Editar .env con valores locales
   set -a
   source .env
   set +a
   ```

2. Inicie PostgreSQL 16 y cree el rol y las bases. Con PostgreSQL local en
   ejecución:

   ```bash
   sudo -u postgres psql -c "CREATE ROLE ecommerce LOGIN PASSWORD 'cambia_esta_clave';"
   psql -h localhost -p "${DB_PORT:-5432}" -U ecommerce -d postgres \
     -f infrastructure/postgres/crear_bases.sql
   ```

   El script crea `catalogo_db`, `ordenes_db`, `carrito_db`, `usuarios_db` y
   `notificaciones_db`. Los `application.yml` usan `5432` por defecto; si en
   `.env` eliges `5433`, exporta `DB_PORT` (o cambia el valor) para que los
   servicios conecten al puerto correcto.

3. Inicie RabbitMQ (puede ser con Docker o instalación local) e importe la
   topología de `infrastructure/rabbitmq/definitions.json` desde el panel de
   administración. Ejemplo con Docker, usando las variables ya exportadas:

   ```bash
   docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 \
     -e RABBITMQ_DEFAULT_USER="$RABBITMQ_USER" \
     -e RABBITMQ_DEFAULT_PASS="$RABBITMQ_PASSWORD" rabbitmq:3.13-management
   ```

   En <http://localhost:15672> (*Overview → Import definitions*) importa
   `infrastructure/rabbitmq/definitions.json`.

4. Arranque los servicios en este orden, cada uno en su propia terminal con las
   variables exportadas: `ms-catalogo`, `ms-ordenes`, `ms-usuarios`,
   `ms-carrito` (ver [backend/ms-carrito/docker-compose.yml](./backend/ms-carrito/docker-compose.yml);
   requiere `export POSTGRES_PASSWORD='una-clave-local'` junto con
   `docker compose up --build`), `api-gateway` y luego el frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   Para `ms-carrito`, su compose usa un contenedor PostgreSQL propio en el
   puerto interno `5432` y el servicio se publica en `8083`.

5. Cargue datos de demostración con el gateway activo:

   ```bash
   bash infrastructure/seed/cargar-productos.sh
   ```

   Use `--reimagenes` para reemplazar imágenes. Las fotos locales deben estar
   en `infrastructure/seed/imagenes/` con nombre `<SKU>.jpg`, `.png` o `.webp`.
6. Abra siempre http://localhost:5173. El Gateway solo permite ese origen por CORS.

## Puesta en marcha en Windows

1. Inicie PostgreSQL y RabbitMQ con Docker Desktop o instalaciones locales.
   Cree el rol `ecommerce` y ejecute
   `infrastructure/postgres/crear_bases.sql` desde `psql`.
2. Copie `.env.example` a `.env` y defina `POSTGRES_PASSWORD` y
   `RABBITMQ_PASSWORD` en la terminal o en el archivo local.
3. Arranque los servicios con Maven desde cada carpeta:

   ```powershell
   mvn spring-boot:run
   ```

   Use el orden `ms-catalogo`, `ms-ordenes`, `ms-usuarios`, `ms-carrito`,
   `api-gateway` y frontend.
4. En `frontend/`, ejecute `npm install` y `npm run dev`. Para el seed, use
   Git Bash o WSL:

   ```bash
   bash infrastructure/seed/cargar-productos.sh --reimagenes
   ```

5. Abra siempre http://localhost:5173.

## Cuenta y correo

La cuenta de demostración es `admin@unl.edu.ec`. `ms-usuarios` la crea al
iniciar (si no existe) con la contraseña inicial `admin`; cámbiala en cualquier
entorno que no sea de demostración local. Todos los correos deben terminar en
`@unl.edu.ec`.

## Pruebas

Desde cada servicio Java:

```bash
mvn test
```

Para el frontend:

```bash
cd frontend
npm run build
```

## Estado y pendientes

- Falta un Docker Compose único para todo el sistema.
- `ms-notificaciones` está pendiente de integrar.
- Los pagos son simulados mediante `simularPago`.
- No hay JWT.
- Las pruebas de integración están pendientes.
