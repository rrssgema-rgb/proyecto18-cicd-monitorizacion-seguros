
# Proyecto 18 - CI/CD y monitorización de seguros

API de clasificación de incidencias de seguros desarrollada con FastAPI.

## Funcionalidades

- Comprobación de salud mediante GET /health.
- Clasificación de incidencias mediante POST /clasificar.
- Identificación de categoría y prioridad.
- Registro de request_id, versión, estado HTTP y duración.
- Proveedor ficticio para pruebas sin coste de API externas.

## Tecnologías

- Python 3.14
- FastAPI
- Pytest
- Ruff
- Docker
- GitHub Actions

## Ejecutar pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Ejecutar análisis estático

```powershell
.\.venv\Scripts\ruff.exe check app tests
```

## Construir imagen Docker

```powershell
docker build -t api-seguros:0.1.0 .
```

## Ejecutar contenedor

```powershell
docker run -d --name api-seguros-local -p 8000:8000 api-seguros:0.1.0
```

## Documentación interactiva

http://localhost:8000/docs

## Integración continua

El workflow de GitHub Actions ejecuta análisis estático, pruebas automatizadas y construcción Docker en las Pull Requests dirigidas a main.
