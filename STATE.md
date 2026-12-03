# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

MVP completo del Taller 9 implementado para el curso **Geografía de Colombia** con mecánica **Niveles**: entrada del niño (`/entrar`, `/api/ingreso`, `/api/yo`, `/api/salida`), pantalla de juego (`/juego`, `/juego/{id}`, `/api/actividades/{id}/jugar`, `/api/actividades/{id}/respuestas`, `/api/intentos`), regla de mecánica Niveles (`app/servicios/mecanica.py`, `/api/progreso`), autenticación segura del docente con PBKDF2-SHA256 (`/docente/ingreso`, `/api/docente/ingreso`, protección de `POST`/`PUT`/`DELETE` en `/api/actividades`), reporte de progreso (`/docente/reporte`, `/api/reporte`) y `README.md` v1.0. Todas las 71 pruebas (`python -m pytest -v`) y `ruff check .` pasan sin errores.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-30 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-30 | Separar esquemas Pydantic (`app/esquemas.py`), servicio (`app/servicios/actividades.py`) y rutas (`app/rutas/actividades.py`) | Mantener las rutas libres de lógica de negocio y validar entradas con código 422 |
| 2026-11-30 | Usar `Annotated[Session, Depends(obtener_sesion)]` en las rutas | Cumplir la regla B008 de Ruff evitando llamadas en valores por defecto |
| 2026-11-30 | Usar `Optional` y `List` de `typing` en modelos y esquemas | Garantizar compatibilidad entre el entorno local (Python 3.9) y CI/Render (Python 3.13) |
| 2026-11-30 | Ejecutar `cargar_datos_iniciales` en `lifespan` verificando si ya existe una clase | Mantener contenido inicial en Render ante reinicios o disco efímero sin duplicar registros |
| 2026-12-03 | Manejar sesiones con `SessionMiddleware` y dependencias `nino_actual` / `docente_actual` en `app/rutas/dependencias.py` | Separar autenticación de niños y docentes sin acoplarla a los servicios |
| 2026-12-03 | Almacenar `Intento.fecha` en UTC-5 sin zona horaria mediante `ahora_colombia()` y `sa_column=Column(DateTime)` | Cumplir el contrato horario y compatibilidad con SQLModel |
| 2026-12-03 | Implementar hash de contraseñas con `PBKDF2-HMAC-SHA256` (600 000 iteraciones, sal de 16 bytes) y `hmac.compare_digest` | Garantizar almacenamiento seguro sin dependencias externas |

## Siguiente paso

Revisar cambios con `git status` / `git diff`, tomar las capturas manuales pendientes en navegador y Swagger (`/docs`), confirmar commits/PRs, etiquetar `v1.0` y verificar el despliegue en Render.
