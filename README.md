# Plataforma lúdica de cursos para niños (v1.0)

## Descripción

Aplicación web educativa orientada al aprendizaje del curso **Geografía de Colombia** mediante la mecánica **Niveles**. Está dirigida a estudiantes de 6 a 10 años, quienes ingresan sin correo electrónico utilizando un código de clase, un alias y un avatar para resolver actividades de selección múltiple sobre regiones naturales, departamentos, capitales y aspectos culturales, y a docentes encargados de administrar las actividades del curso y consultar el progreso individual.

## Funcionalidades

- **H1. Gestión de actividades del curso:** Permite al docente autenticado crear, consultar, actualizar y eliminar actividades de cinco o más preguntas con tres o cuatro opciones cada una.
- **H2. Carga inicial de contenido:** Inserta automáticamente, cuando la base de datos carece de clases, una clase inicial (`COL401`), tres estudiantes ficticios y tres actividades de Geografía de Colombia.
- **H3. Ingreso del niño sin correo electrónico:** Facilita el acceso del estudiante mediante código de clase, selección de alias y elección entre seis avatares (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`).
- **H4. Resolución de actividades con retroalimentación inmediata:** Presenta las preguntas una a una sin exponer la respuesta correcta, informa inmediatamente si la selección fue acertada y registra cada intento finalizado con fecha en hora de Colombia (`UTC-5`).
- **H5. Regla de la mecánica Niveles:** Mantiene abierto el nivel inicial (`orden = 1`) y desbloquea de forma permanente el nivel siguiente cuando el estudiante alcanza al menos el 80 % de aciertos en un intento.
- **H6. Reporte de progreso para el docente:** Presenta el resumen por estudiante con número de intentos, actividades distintas completadas, tiempo acumulado de juego y filtro por alias.

## Requisitos

- Python 3.11 o superior.
- Dependencias de producción definidas en `requirements.txt` (`fastapi`, `uvicorn`, `jinja2`, `python-multipart`, `sqlmodel`, `itsdangerous`).
- Dependencias de desarrollo y verificación definidas en `requirements-dev.txt` (`pytest`, `httpx`, `ruff`, `pre-commit`, `fpdf2`).

## Ejecución local

1. Crear y activar el entorno virtual en PowerShell e instalar las dependencias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

2. Definir las variables de entorno requeridas en PowerShell:

```powershell
$env:SECRET_KEY = [clave secreta aleatoria]
$env:DOCENTE_CONTRASENA = [contraseña del docente]
```

3. Iniciar el servidor de desarrollo:

```powershell
uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación interactiva OpenAPI en `http://127.0.0.1:8000/docs`.

## Pruebas

Para ejecutar el conjunto completo de pruebas automatizadas y la verificación de estilo con Ruff:

```powershell
python -m pytest -v
ruff check .
```

## Despliegue

El despliegue continuo en Render está configurado en `render.yaml`, utilizando `pip install -r requirements.txt` como comando de compilación, `uvicorn app.main:app --host 0.0.0.0 --port $PORT` como comando de inicio y `/salud` como ruta de comprobación de estado. En el panel de variables de entorno de Render se debe configurar `DOCENTE_CONTRASENA` con la contraseña deseada para crear automáticamente el usuario `docente` al arrancar cuando no existan docentes registrados; `SECRET_KEY` se genera automáticamente según la definición de `render.yaml`.

El flujo de integración continua en `.github/workflows/ci.yml` ejecuta `ruff check .`, `pytest -v` y una verificación de arranque sobre `/salud` en cada `push` a `main` y en cada `pull_request`, condicionando el despliegue automático en Render a la aprobación de estas comprobaciones (`autoDeployTrigger: checksPass`).

## Dirección pública

https://plataforma-ludica-0wda.onrender.com

## Limitaciones conocidas

- En Render, la persistencia utiliza SQLite sobre un sistema de archivos temporal. En el plan gratuito, este almacenamiento se reinicia en cada despliegue y al reactivar el servicio después de una suspensión por inactividad, por lo que los intentos registrados se pierden y tanto el contenido inicial como el usuario docente vuelven a crearse al iniciar la aplicación.
- El endpoint `GET /api/actividades` es de acceso público e incluye el campo `respuesta_correcta` en las preguntas listadas.
- Durante la resolución de una actividad en el navegador, el conteo de `aciertos` enviado a `POST /api/intentos` es calculado y remitido por el cliente web.
