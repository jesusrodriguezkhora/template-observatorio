# Despliegue en Kutone

Cómo subir una implementación del observatorio al servidor web de Khora (Kutone).

**Antes de empezar, es obligatorio conocer el repositorio [Web-Server-NGINX-PHPFPM](https://github.com/KhoraUrbanThinkers/Web-Server-NGINX-PHPFPM), y en especial el apartado [Introducción de una nueva página web en el servidor web](https://github.com/KhoraUrbanThinkers/Web-Server-NGINX-PHPFPM/tree/main/Docker_Nginx#introducci%C3%B3n-de-una-nueva-p%C3%A1gina-web-en-el-servidor-web).**

## Cómo queda montado

```
Navegador ──HTTPS──▶ nginx (Kutone)
                       ├── /        → ficheros del frontend (frontend/dist)
                       └── /api/    → upstream → contenedor del backend (puerto BACKEND_PORT)
                                                   ├── data/ (volumen): base de datos, copias y ficheros subidos
                                                   └── red noreply_mail_engine_default → Noreply Mail Engine (correos)
```

Frontend y API van en el mismo dominio, así que no hace falta CORS y la cookie de sesión funciona sin configuración extra.

## Ficheros de esta carpeta

| Fichero | Qué es |
| ------- | ------ |
| [docker-compose.yml](./docker-compose.yml) | Levanta el backend en un contenedor |
| [.env.example](./.env.example) | Variables de docker compose: nombre de la implementación y puerto |
| [backend.env.example](./backend.env.example) | Configuración del backend en producción |
| [nginx/observatorio.dominio.es.conf](./nginx/observatorio.dominio.es.conf) | Configuración de la página en nginx |
| [nginx/backend-observatorio-upstream.conf](./nginx/backend-observatorio-upstream.conf) | Servidor *upstream* del backend para nginx |

La imagen del backend se construye con [backend/Dockerfile](../backend/Dockerfile). Al arrancar, el contenedor aplica las migraciones pendientes y levanta la API ([backend/docker-entrypoint.sh](../backend/docker-entrypoint.sh)).

## 1. Backend

En el servidor, clona el repositorio de la implementación y entra en `deploy/`:

```bash
cd deploy
cp .env.example .env                    # OBSERVATORIO y BACKEND_PORT
cp backend.env.example backend.env      # dominio y configuración del backend
```

- En **`.env`**, `OBSERVATORIO` es el nombre corto de la implementación (ej.: `torrevieja`) y `BACKEND_PORT`, un puerto libre del servidor (ej.: `8050`).
- En **`backend.env`**, sustituye `observatorio.dominio.es` por el dominio real en `FRONTEND_URL` y `CORS_ORIGINS`.

El backend envía los correos por el Noreply Mail Engine, así que su red tiene que existir:

```bash
docker network ls | grep noreply_mail_engine_default
```

Construye la imagen y levanta el contenedor:

```bash
docker compose up -d --build
docker compose ps                       # el estado debe acabar en "healthy"
curl http://localhost:<BACKEND_PORT>/api/health
```

Comprueba que llega al servicio de correo:

```bash
docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://python_docker_noreply_send_email_service:8000/api/health', timeout=5).read())"
```

Debe responder `b'{"result":"Service Accepting Requests"}'`.

Crea el primer usuario de administración (pide la contraseña):

```bash
docker compose exec backend python -m app.cli crear-usuario --email admin@dominio.es --nombre "Nombre" --rol administracion
```

## 2. Frontend

Revisa la configuración de la implementación en `frontend/src/config/` (sobre todo `municipality.js`) y compila. Con Docker no hace falta instalar Node en el servidor:

```bash
cd ..   # raíz del repositorio
docker run --rm -v "$PWD/frontend":/app -w /app \
  -e VITE_API_URL=/api \
  -e VITE_MAP_TILE_KEY=<clave de CARTO, o vacía para OpenStreetMap> \
  node:22-alpine sh -c "npm ci && npm run build"
```

Copia el contenido de `frontend/dist/` en la carpeta que nginx sirve como `/var/www/observatorio_<implementación>`, según el repositorio del servidor web.

## 3. nginx

1. Copia los dos ficheros de `nginx/` donde corresponda según el repositorio del servidor web, renombrándolos con la implementación (ej.: `observatoriotorrevieja.khoraurbanthinkers.es.conf` y `backend-observatorio-torrevieja-upstream.conf`).
2. En el **upstream**, cambia su nombre y sustituye `<IP_SERVER>` y `<BACKEND_PORT>`.
3. En el **server**, sustituye el dominio (`server_name` y `userid_domain`), la carpeta de `root` y el nombre del upstream en `proxy_pass`.
4. Comprueba la configuración y recarga nginx como indica el repositorio del servidor web.

`acl/allow-internal` y `acl/deny-all` limitan el acceso a la red interna, igual que en el resto de páginas. Si el observatorio tiene que ser público, quita esas dos líneas.

## 4. Primera carga de datos

Entra en el dominio con el usuario de administración y, en **Carga de datos**, sube las cuatro MasterView. También se puede hacer desde el servidor, copiando los Excel en `deploy/data/`:

```bash
docker compose exec backend python -m app.cli importar-excel \
  --auxiliar data/MasterViewAuxiliar.xlsx --proyectos data/MasterViewProyectos.xlsx \
  --actuaciones data/MasterViewActuaciones.xlsx --iijj data/MasterViewIIJJ.xlsx
```

## Actualizar a una versión nueva

```bash
git pull
cd deploy
docker compose up -d --build            # aplica las migraciones al arrancar
```

Si ha cambiado el frontend, vuelve a compilarlo y a copiar `frontend/dist/` (paso 2).

## Datos y copias de seguridad

Todo lo que no es código está en **`deploy/data/`**:

- `observatorio.db`: la base de datos.
- `backups/`: la copia que se hace automáticamente antes de cada carga de Excel.
- `ficheros/`: las MasterView de cada carga.

Para hacer una copia completa basta con copiar esa carpeta.