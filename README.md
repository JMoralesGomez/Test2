# Laboratorio CI/CD: DevOps y DevSecOps

Repositorio didáctico en español para acompañar la clase de pipelines CI/CD. Contiene una API pequeña en Flask, pruebas automatizadas, contenedor no root y dos workflows de GitHub Actions: un flujo DevOps de calidad y construcción, y un flujo DevSecOps con controles de seguridad que pueden detener la ejecución.

## Qué incluye

- **Aplicación:** `GET /`, `GET /health` y `GET /api/v1/productos`.
- **Pruebas:** Pytest prueba respuestas, códigos HTTP y cabeceras defensivas.
- **Imagen:** Dockerfile basado en Python slim, usuario sin privilegios y healthcheck.
- **CI DevOps:** instala, prueba, construye la imagen y verifica endpoints.
- **CI DevSecOps:** añade Gitleaks, Semgrep (SAST), pip-audit (SCA), Trivy (imagen) y ZAP Baseline (DAST pasivo).

## Requisitos locales

- Python 3.12 o superior y pip.
- Docker Desktop o Docker Engine con Compose v2 para contenedor y escáneres.
- Git para detectar también secretos agregados anteriormente.

## Ejecutar la aplicación

### Con Python

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest
python app.py
```

En otra terminal: `curl http://127.0.0.1:5000/health` y `curl http://127.0.0.1:5000/api/v1/productos`.

### Con Docker Compose

```bash
docker compose up --build
docker compose down
```

La aplicación queda en `http://localhost:5000`. Compose aplica filesystem de solo lectura, elimina capacidades y evita escalamiento de privilegios. No se requieren variables ni secretos.

## Ejecutar controles localmente

Con la aplicación Python instalada y Docker disponible:

```bash
docker run --rm -v "${PWD}:/repo" zricethezav/gitleaks:latest detect --source=/repo --config=/repo/.gitleaks.toml --no-git --redact
docker run --rm -v "${PWD}:/src" semgrep/semgrep semgrep scan --config p/owasp-top-ten --config /src/.semgrep.yml --error /src
python -m pip install pip-audit
pip-audit -r requirements.txt
docker build -t devsecops-lab:local .
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image --severity HIGH,CRITICAL --exit-code 1 --ignore-unfixed devsecops-lab:local
```

Para DAST, deja la aplicación ejecutándose en `localhost:5000` y lanza ZAP Baseline:

```bash
docker run --rm -t --network host -v "${PWD}:/zap/wrk/:rw" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://127.0.0.1:5000 -m 2 -r zap-report.html
```

`--network host` funciona en runners Linux y Linux/macOS con Docker compatible. En Docker Desktop para Windows, el modo host puede diferir; usa WSL2 o corre ZAP desde un contenedor en la misma red Docker apuntando al nombre del servicio. La línea es un ejemplo local; GitHub Actions usa runner Linux hospedado.

## Cómo usarlo en GitHub

1. Crea un repositorio vacío en GitHub.
2. En esta carpeta, ejecuta `git init`, `git add .`, `git commit -m "Agregar laboratorio CI/CD DevSecOps"`, configura `git remote add origin URL_DEL_REPOSITORIO` y `git push -u origin main`.
3. En **Actions**, habilita los workflows si GitHub lo solicita. Ambos se ejecutan en `push`, `pull_request` y manualmente (`workflow_dispatch`).
4. Abre cada ejecución para comparar el flujo DevOps con el flujo DevSecOps y consulta el artefacto `informe-zap` al final del segundo.

### Secrets y permisos

No se necesitan secrets, tokens personales ni permisos de escritura. Los workflows declaran solamente `contents: read`. Gitleaks corre como CLI en contenedor y no requiere `GITHUB_TOKEN`; Semgrep no sube resultados a un servicio externo. GitHub Actions debe estar habilitado en la configuración del repositorio. No hay despliegue a producción.

## Etapas del flujo y criterios de fallo

| Etapa | Herramienta | Qué valida | Cuándo falla |
|---|---|---|---|
| CI | Pytest | Contrato HTTP, salud y cabeceras | Pruebas fallidas o error de instalación |
| Build | Docker | Que la imagen se pueda construir | Instrucciones o dependencias inválidas |
| Secret scanning | Gitleaks | Credenciales reconocibles en el árbol versionado | Se detecta un secreto; revócalo y reemplázalo, no basta con borrarlo del último commit |
| SAST | Semgrep | Patrones de riesgo y reglas OWASP Top 10 | Hallazgo que el escáner clasifica como error |
| SCA | pip-audit | CVE conocidas en dependencias Python directas declaradas | Dependencia vulnerable; actualizar y volver a revisar |
| Escaneo de contenedor | Trivy | CVE HIGH/CRITICAL corregibles de la imagen | Se encuentra al menos una vulnerabilidad según umbral |
| DAST | ZAP Baseline | Pruebas pasivas de HTTP contra app desplegada en el runner | Error operativo o alerta con severidad que alcanza el umbral por defecto |

Gitleaks puede bloquear una credencial intencional en ejercicios; usar únicamente valores falsos. En producción, fija las imágenes de herramientas por digest y actualiza versiones de Actions de forma controlada. Los escáneres dan señales, no una prueba de ausencia de vulnerabilidades: revisa falsos positivos y excepciones con justificación.

## Diferencia pedagógica

El workflow **DevOps** automatiza integración, pruebas y construcción repetible. El workflow **DevSecOps** conserva esa base y agrega controles tempranos y continuos. Ambos workflows son independientes y corren en paralelo al recibir el mismo evento: sirven para comparación didáctica; en un sistema real se suele hacer que la promoción dependa de los controles requeridos. El workflow DevSecOps funciona como gate de CI, pero no publica una imagen ni despliega a producción.

## Experimentos para la clase

1. Cambia temporalmente la respuesta de `/health` y observa cómo Pytest detecta la regresión.
2. Agrega en un archivo temporal una cadena ficticia similar a un token y observa Gitleaks; no uses secretos reales.
3. Agrega un patrón `app.run(..., debug=True)` y verifica la regla local Semgrep.
4. Cambia una dependencia por una versión vulnerable conocida en un branch de práctica y analiza la salida de pip-audit; revierte el cambio al terminar.
5. Compara el informe ZAP con las cabeceras configuradas en `app.py`.

## Estructura

```text
app.py, tests/          API y pruebas
Dockerfile              Imagen de ejecución
compose.yaml            Contenedor local endurecido
.github/workflows/      Pipelines DevOps y DevSecOps
.gitleaks.toml          Configuración de detección de secretos
.semgrep.yml            Regla SAST didáctica propia
```

## Licencia

Material de laboratorio educativo. Reutilizable y modificable para docencia.
