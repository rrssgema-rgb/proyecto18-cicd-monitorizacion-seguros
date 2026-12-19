# Proyecto 18 â€“ CI/CD y monitorizaciÃ³n de una API de seguros

## 1. DescripciÃ³n del proyecto

Desarrollo y despliegue de una API REST para la clasificaciÃ³n automÃ¡tica de incidencias de seguros, utilizando FastAPI y un proveedor de demostraciÃ³n.

El proyecto implementa un flujo de integraciÃ³n continua (CI), despliegue continuo controlado (CD), monitorizaciÃ³n y recuperaciÃ³n ante fallos mediante rollback.

El objetivo es disponer de un servicio desplegable, verificable y monitorizado, siguiendo buenas prÃ¡cticas de automatizaciÃ³n, seguridad y trazabilidad.

## 2. Funcionalidades

- ComprobaciÃ³n del estado del servicio mediante `GET /health`.
- ClasificaciÃ³n de incidencias mediante `POST /clasificar`.
- IdentificaciÃ³n de categorÃ­a y prioridad.
- GeneraciÃ³n de identificadores Ãºnicos de peticiÃ³n (`request_id`).
- Registro de versiÃ³n, mÃ©todo, ruta, estado HTTP y duraciÃ³n.
- GestiÃ³n controlada de errores del proveedor.
- Proveedor ficticio para realizar pruebas sin consumir APIs externas.

### Endpoints

| MÃ©todo | Endpoint | DescripciÃ³n |
|---|---|---|
| GET | `/health` | Comprueba el estado y la versiÃ³n de la API. |
| POST | `/clasificar` | Clasifica una incidencia de seguros. |
| GET | `/docs` | DocumentaciÃ³n interactiva de FastAPI. |

Ejemplo de peticiÃ³n:

```json
{
  "texto": "He tenido un accidente con mi vehÃ­culo y necesito asistencia"
}
```

## 3. TecnologÃ­as utilizadas

- Python 3.14
- FastAPI
- Pytest
- Ruff
- Docker
- uv
- Git y GitHub
- GitHub Actions
- AWS IAM y OpenID Connect (OIDC)
- Amazon ECR
- Amazon ECS con Fargate
- Amazon CloudWatch

## 4. Estructura del proyecto

```text
proyecto18-cicd-monitorizacion-seguros/
â”‚
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ main.py
â”‚   â””â”€â”€ provider.py
â”‚
â”œâ”€â”€ tests/
â”‚   â””â”€â”€ test_api.py
â”‚
â”œâ”€â”€ scripts/
â”‚
â”œâ”€â”€ evidencias/
â”‚
â”œâ”€â”€ .github/
â”‚   â””â”€â”€ workflows/
â”‚       â”œâ”€â”€ ci.yml
â”‚       â””â”€â”€ deploy-staging.yml
â”‚
â”œâ”€â”€ Dockerfile
â”œâ”€â”€ pyproject.toml
â”œâ”€â”€ uv.lock
â”œâ”€â”€ task-definition.json
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

## 5. EjecuciÃ³n local

### InstalaciÃ³n de dependencias

```powershell
uv sync --locked
```

### Ejecutar pruebas automatizadas

```powershell
python -m pytest -v
```

Las pruebas comprueban:

- Respuesta correcta del endpoint de salud.
- ClasificaciÃ³n vÃ¡lida de incidencias.
- ValidaciÃ³n de entradas incorrectas.
- GestiÃ³n de errores del proveedor.
- Ausencia del texto de usuario en los registros de aplicaciÃ³n.

### AnÃ¡lisis estÃ¡tico

```powershell
python -m ruff check .
```

### ConstrucciÃ³n de imagen Docker

```powershell
docker build -t api-seguros:0.1.0 .
```

### EjecuciÃ³n del contenedor

```powershell
docker run -d --name api-seguros-local -p 8000:8000 api-seguros:0.1.0
```

DocumentaciÃ³n interactiva:

`http://localhost:8000/docs`

## 6. IntegraciÃ³n continua (CI)

El workflow `ci.yml` implementa la integraciÃ³n continua mediante GitHub Actions.

Se ejecuta ante Pull Requests dirigidas a `main` y ante actualizaciones de la rama principal.

El proceso incluye:

1. Checkout del repositorio.
2. InstalaciÃ³n de Python y dependencias bloqueadas mediante `uv.lock`.
3. AnÃ¡lisis estÃ¡tico con Ruff.
4. EjecuciÃ³n de pruebas automatizadas con Pytest.
5. ConstrucciÃ³n de la imagen Docker.
6. PublicaciÃ³n de la imagen en Amazon ECR cuando se cumplen las condiciones configuradas para la rama principal.

Las acciones externas utilizadas estÃ¡n fijadas a versiones identificadas mediante SHA de commit.

### ValidaciÃ³n de errores

Se introdujo deliberadamente un fallo en el cÃ³digo para comprobar que el pipeline detectaba el problema y bloqueaba la integraciÃ³n.

Posteriormente se corrigiÃ³ el error y se verificÃ³ la recuperaciÃ³n del pipeline.

## 7. Seguridad y autenticaciÃ³n AWS

La comunicaciÃ³n entre GitHub Actions y AWS utiliza OpenID Connect (OIDC).

Se configuraron roles IAM independientes para:

- PublicaciÃ³n de imÃ¡genes en ECR.
- Despliegue de la aplicaciÃ³n en ECS.

La autenticaciÃ³n utiliza credenciales temporales, evitando almacenar claves de acceso permanentes de AWS en el repositorio.

El despliegue utiliza el entorno protegido `staging`, restringido a la rama `main`.

Los permisos IAM se limitan a las operaciones necesarias para cada proceso.

## 8. PublicaciÃ³n de imÃ¡genes en Amazon ECR

Las imÃ¡genes Docker se almacenan en el repositorio privado:

`api-seguros`

RegiÃ³n AWS: `eu-north-1` (Europe â€“ Stockholm).

Cada publicaciÃ³n queda identificada mediante el SHA del commit y su digest SHA256.

El despliegue utiliza referencias de imagen por digest:

`repositorio@sha256:digest`

De esta forma se garantiza que se despliega exactamente la imagen previamente validada, sin reconstruirla durante el proceso de despliegue.

## 9. Despliegue en Amazon ECS / Fargate

Se configurÃ³ un entorno de staging mediante:

- ClÃºster ECS: `api-seguros-staging`.
- Servicio ECS: `api-seguros-staging-service`.
- Familia de tareas: `api-seguros-staging`.
- Plataforma: AWS Fargate.
- Contenedor: `api-seguros`.
- Puerto de aplicaciÃ³n: `8000`.

El despliegue se inicia manualmente mediante el workflow:

`.github/workflows/deploy-staging.yml`

El workflow:

1. Valida el formato del digest SHA256.
2. Obtiene credenciales AWS mediante OIDC.
3. Comprueba que la imagen existe en ECR.
4. Registra una nueva definiciÃ³n de tarea ECS.
5. Actualiza el servicio de staging.
6. Espera a que ECS alcance el estado estable.
7. Verifica el resultado del despliegue.

La imagen se identifica por su digest inmutable y no se reconstruye durante el despliegue.

## 10. MonitorizaciÃ³n con Amazon CloudWatch

Durante las pruebas de despliegue en staging se configuró el grupo de registros:

`/ecs/api-seguros-staging`

La aplicación generaba registros con la siguiente información:

- Identificador de petición (`request_id`).
- Versión desplegada.
- Método HTTP.
- Ruta solicitada.
- Estado HTTP.
- Duración de la petición en milisegundos.

No se registra el texto de las incidencias enviado por los usuarios.

También se preparó el dashboard `Dashboard-API-Seguros`, con indicadores de errores HTTP 4xx y 5xx y latencia media de las peticiones.

Una vez finalizadas las pruebas y eliminado el entorno temporal de staging, el grupo de registros dejó de estar disponible. Por tanto, el dashboard no se mantiene operativo como monitorización de un servicio en ejecución.

## 11. Despliegue de una segunda versiÃ³n y rollback

Se desarrollÃ³ una segunda versiÃ³n de la aplicaciÃ³n incorporando el campo `release: v2` en la respuesta del endpoint `/health`.

Se ejecutaron nuevamente las pruebas automatizadas y el anÃ¡lisis estÃ¡tico antes de publicar la nueva imagen.

### IdentificaciÃ³n de las imÃ¡genes

| VersiÃ³n | IdentificaciÃ³n |
|---|---|
| V1 | Digest SHA256 original publicado en ECR |
| V2 | Digest SHA256 de la segunda publicaciÃ³n |

### Procedimiento de despliegue

La versiÃ³n 2 se publicÃ³ mediante el pipeline CI y se desplegÃ³ en staging mediante `workflow_dispatch`, proporcionando su digest SHA256.

Se verificÃ³ su funcionamiento mediante el endpoint `/health`, que devolviÃ³ el campo `release: v2`.

### Procedimiento de rollback

Para demostrar la recuperaciÃ³n se volviÃ³ a ejecutar el workflow de despliegue manual, proporcionando el digest original de V1.

ECS registrÃ³ una nueva revisiÃ³n de la definiciÃ³n de tarea y actualizÃ³ el servicio utilizando la imagen original, sin reconstruirla.

Se verificÃ³ que el endpoint `/health` volvÃ­a a responder sin el campo `release: v2`.

Esto demuestra la posibilidad de recuperar una versiÃ³n anterior mediante su digest inmutable.

## 12. Estrategia de despliegue, recuperaciÃ³n y mantenimiento

### Estrategia de despliegue

El despliegue se realiza primero en staging, donde se comprueba la disponibilidad del servicio y su funcionamiento antes de considerar una eventual promociÃ³n a producciÃ³n.

La promociÃ³n a producciÃ³n requerirÃ­a un entorno independiente y sus correspondientes controles de acceso, validaciÃ³n y aprobaciÃ³n.

### Compatibilidad de datos

La aplicaciÃ³n actual no utiliza una base de datos persistente, por lo que no necesita migraciones ni procedimientos de restauraciÃ³n de datos.

Si se incorpora persistencia en futuras versiones, las modificaciones de esquema deberÃ¡n realizarse mediante migraciones compatibles con versiones anteriores, con copias de seguridad y pruebas de restauraciÃ³n antes de los cambios.

### RecuperaciÃ³n

La recuperaciÃ³n de la aplicaciÃ³n se realiza desplegando una imagen previamente validada mediante su digest SHA256.

El rollback de la imagen no revierte automÃ¡ticamente posibles modificaciones futuras de bases de datos; estas deberÃ¡n gestionarse mediante un procedimiento independiente.

## 13. Evidencias

La carpeta `evidencias/` contiene capturas y documentos que acreditan:

- Estructura y configuraciÃ³n del proyecto.
- Pruebas automatizadas y anÃ¡lisis estÃ¡tico.
- ConstrucciÃ³n Docker.
- Ejecuciones de GitHub Actions.
- DetecciÃ³n de fallos deliberados.
- ConfiguraciÃ³n de AWS IAM y OIDC.
- PublicaciÃ³n de imÃ¡genes en ECR.
- ConfiguraciÃ³n de ECS y Fargate.
- Despliegue y comprobaciÃ³n funcional de staging.
- Registros y dashboard de CloudWatch.
- Despliegue de V2 y recuperaciÃ³n mediante rollback a V1.

## 14. Limpieza de recursos AWS

Al finalizar las pruebas se realizó la limpieza de los recursos temporales de staging para evitar costes innecesarios.

Se eliminaron:

- Servicio ECS `api-seguros-staging-service`.
- Clúster ECS `api-seguros-staging`.
- Grupo de seguridad específico de staging.
- Grupo de registros de CloudWatch `/ecs/api-seguros-staging`.
- Revisiones de la definición de tareas `api-seguros-staging`.

Se conservó el repositorio privado de Amazon ECR `api-seguros`, compartido con el Proyecto 17, para no afectar a los recursos de ese proyecto.

La limpieza se realizó después de completar las pruebas de despliegue y recuperación.

---

**Proyecto:** MÃ¡ster en IngenierÃ­a de IA
**PrÃ¡ctica:** Proyecto 18 â€“ CI/CD y monitorizaciÃ³n de seguros
