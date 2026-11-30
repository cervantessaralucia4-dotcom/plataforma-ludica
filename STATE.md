# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual

Especificación del MVP (`specs/spec.md` y `specs/respuestas-cliente.md`), modelo de datos SQLModel (`app/modelos/__init__.py`, `app/db.py`), API CRUD de actividades (`/api/actividades`) y carga inicial idempotente (`app/datos_iniciales.py`) del curso Geografía de Colombia con mecánica Niveles terminados. Las 21 pruebas (`pytest -v`) y `ruff check .` pasan al 100 %.

## Decisiones

| Fecha | Decisión | Motivo |
| --- | --- | --- |
| 2026-11-30 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-30 | Separar esquemas Pydantic (`app/esquemas.py`), servicio (`app/servicios/actividades.py`) y rutas (`app/rutas/actividades.py`) | Mantener las rutas libres de lógica de negocio y validar entradas con código 422 |
| 2026-11-30 | Usar `Annotated[Session, Depends(obtener_sesion)]` en las rutas | Cumplir la regla B008 de Ruff evitando llamadas en valores por defecto |
| 2026-11-30 | Usar `Optional` y `List` de `typing` en modelos y esquemas | Garantizar compatibilidad entre el entorno local (Python 3.9) y CI/Render (Python 3.13) |
| 2026-11-30 | Ejecutar `cargar_datos_iniciales` en `lifespan` verificando si ya existe una clase | Mantener contenido inicial en Render ante reinicios o disco efímero sin duplicar registros |

## Siguiente paso

Taller 9: entrada del niño con código de clase, alias y avatar, pantalla de juego y regla de la mecánica Niveles (desbloqueo con 80 % de aciertos).
