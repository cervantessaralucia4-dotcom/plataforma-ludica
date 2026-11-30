# Especificación

## Contexto

El cliente es una empresa de juegos de mesa educativos sobre las regiones de Colombia que vende sus productos en colegios. Los docentes solicitaron una versión digital disponible en cualquier momento para que niños de 6 a 10 años aprendan las regiones naturales, los departamentos, sus capitales y datos culturales (comida, música y paisajes) de todas las regiones del país.

El producto mínimo viable (MVP) implementa la plataforma web del curso **Geografía de Colombia** con la mecánica **Niveles**, permitiendo que los docentes gestionen actividades de preguntas y consulten el progreso de cada niño, y que los niños ingresen sin correo electrónico (mediante código de clase, alias y avatar) para avanzar por niveles desbloqueables al alcanzar al menos el 80 % de aciertos.

## Historias de usuario

### H1. El docente gestiona las actividades del curso

Como docente, quiero crear, listar, consultar, actualizar y eliminar actividades con sus preguntas, para organizar los niveles del curso Geografía de Colombia.

**Criterios de aceptación**

- Dado que una actividad incluye título no vacío, orden entero desde 1, descripción opcional y al menos 5 preguntas con 3 o 4 opciones y una respuesta correcta incluida en esas opciones, cuando el docente la crea vía `POST /api/actividades`, entonces la plataforma responde `201` y devuelve la actividad con su `id` y el `id` de cada pregunta.
- Dado que existen actividades registradas, cuando el docente consulta `GET /api/actividades` o `GET /api/actividades/{id}`, entonces recibe código `200` con las actividades ordenadas ascendentemente por `orden` y cada una con sus preguntas (o `404` si el `id` no existe).
- Dado que existe una actividad registrada, cuando el docente la actualiza con `PUT /api/actividades/{id}` o la elimina con `DELETE /api/actividades/{id}`, entonces la actualización responde `200` reemplazando título, descripción, orden y preguntas anteriores, y la eliminación responde `204` borrando también sus preguntas (o `404` si no existe).
- Dado que se envía una actividad con título vacío, con menos de 5 preguntas, con alguna pregunta de menos de 3 o más de 4 opciones, o con una respuesta correcta que no está en las opciones, cuando se procesa la petición, entonces la plataforma responde `422` y no guarda cambios.

### H2. La plataforma inicia con contenido del curso

Como docente, quiero que la plataforma cargue contenido inicial del curso Geografía de Colombia al arrancar, para contar desde el inicio con una clase, niños ficticios y actividades listas para usar.

**Criterios de aceptación**

- Dado que la base de datos no tiene ninguna clase registrada, cuando inicia la aplicación, entonces se carga 1 clase con un código de 6 caracteres, 3 niños ficticios con alias y uno de los 6 avatares permitidos, y 3 actividades de al menos 5 preguntas del curso Geografía de Colombia con 3 o 4 opciones y una respuesta correcta cada una.
- Dado que la base de datos ya contiene al menos una clase registrada, cuando la aplicación se reinicia o ejecuta nuevamente la carga inicial, entonces no inserta registros duplicados y mantiene exactamente 1 clase, 3 niños y 3 actividades iniciales.

### H3. El niño entra con el código de la clase, su alias y un avatar

Como niño, quiero ingresar escribiendo el código de mi clase, eligiendo mi alias y seleccionando un avatar, para entrar a jugar sin necesidad de correo electrónico ni contraseña.

**Criterios de aceptación**

- Dado que existe una clase registrada con un código de 6 caracteres, cuando el niño escribe ese código, entonces la plataforma muestra la lista de alias de los niños pertenecientes a esa clase y los 6 avatares válidos (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`).
- Dado que el niño selecciona su alias de la lista y uno de los 6 avatares, cuando confirma su entrada, entonces accede a la plataforma identificado con ese alias y avatar sin requerir correo electrónico.
- Dado que el niño escribe un código de clase que no existe o no tiene 6 caracteres válidos, cuando intenta ingresar, entonces la plataforma no permite el acceso e indica que el código de clase no es válido.

### H4. El niño resuelve una actividad y sabe de inmediato si acertó

Como niño, quiero responder las preguntas de una actividad una a una y saber de inmediato si acerté, para aprender sobre las regiones, departamentos y capitales de Colombia.

**Criterios de aceptación**

- Dado que el niño inicia una actividad con un mínimo de 5 preguntas de 3 o 4 opciones cada una, cuando selecciona una opción y la envía, entonces la plataforma le indica de inmediato si la respuesta es correcta o incorrecta.
- Dado que el niño responde todas las preguntas de la actividad, cuando termina la última pregunta, entonces la plataforma registra un intento con los `aciertos`, el `total` de preguntas, la `duracion_segundos`, la `fecha` y calcula el porcentaje de aciertos como `(aciertos / total) * 100`.

### H5. La plataforma aplica la regla de la mecánica

Como niño, quiero que cada actividad funcione como un nivel y que al alcanzar al menos el 80 % de aciertos se desbloquee el siguiente nivel, para avanzar progresivamente en el curso.

**Criterios de aceptación**

- Dado que las actividades están ordenadas por su campo `orden`, cuando el niño accede a la ruta de niveles por primera vez, entonces el nivel 1 (`orden = 1`) está siempre abierto y los niveles posteriores permanecen bloqueados.
- Dado que el niño finaliza un intento en un nivel de 5 preguntas y obtiene 4 o 5 aciertos (80 % o 100 %), cuando termina la actividad, entonces se desbloquea el siguiente nivel; si obtiene 3 aciertos o menos (60 % o menos), el siguiente nivel permanece bloqueado.
- Dado que el niño ya desbloqueó un nivel superior, cuando repite el nivel anterior y obtiene menos del 80 % de aciertos en ese nuevo intento, entonces el nivel ya abierto permanece abierto y no se vuelve a cerrar.

### H6. El docente consulta el progreso de cada niño

Como docente, quiero consultar el progreso de cada niño de mi clase, para conocer su avance por nivel, su tiempo de juego y las actividades que ha completado.

**Criterios de aceptación**

- Dado que un niño ha realizado uno o varios intentos en distintos niveles, cuando el docente consulta el progreso de su clase, entonces visualiza para cada niño el mejor porcentaje de aciertos obtenido en cada nivel.
- Dado que un niño ha finalizado múltiples intentos, incluso repitiendo una misma actividad, cuando el docente consulta sus métricas, entonces el tiempo de juego corresponde a la suma de `duracion_segundos` de todos sus intentos y las actividades completadas se cuentan sin repetir.

## Requisitos funcionales

| Código | Requisito | Historia |
| --- | --- | --- |
| RF1 | Exponer endpoints REST CRUD (`GET`, `POST`, `GET/{id}`, `PUT/{id}`, `DELETE/{id}`) en `/api/actividades` con validación de esquema (422) y estado 404 para recursos inexistentes. | H1 |
| RF2 | Ejecutar una carga inicial idempotente al iniciar la aplicación con 1 clase (código de 6 caracteres), 3 niños ficticios y 3 actividades de 5 preguntas sobre Geografía de Colombia. | H2 |
| RF3 | Permitir el ingreso del niño mediante código de clase de 6 caracteres, selección de alias de la clase y elección entre los 6 avatares (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`). | H3 |
| RF4 | Presentar preguntas con 3 o 4 opciones y una única respuesta correcta, entregando retroalimentación inmediata y registrando cada intento terminado con `aciertos`, `total`, `duracion_segundos` y `fecha`. | H4 |
| RF5 | Evaluar la regla de la mecánica Niveles: nivel 1 siempre abierto, desbloqueo del siguiente nivel con `>= 80 %` de aciertos en un intento, y conservación permanente de niveles ya abiertos. | H5 |
| RF6 | Calcular y mostrar al docente el mejor porcentaje por nivel de cada niño, la suma del tiempo de juego en segundos y el conteo de actividades completadas sin repetir. | H6 |

## Requisitos no funcionales

| Código | Requisito | Cómo se verifica |
| --- | --- | --- |
| RNF1 | Las pruebas de aceptación y unitarias usan base de datos SQLite en memoria sin alterar `plataforma.db`. | Ejecución de `python -m pytest -v` con todos los tests pasando. |
| RNF2 | El código cumple las reglas de estilo de Ruff (longitud máxima 100, reglas E, F, B, I) y separación de capas (`rutas`, `servicios`, `modelos`). | Ejecución de `ruff check .` sin errores y revisión de estructura. |
| RNF3 | La carga inicial es idempotente y se ejecuta en el ciclo de vida (`lifespan`) de FastAPI para soportar reinicios o pérdida de disco efímero en Render. | Prueba `test_carga_inicial_no_duplica_los_datos` y reinicio local verificando `/api/actividades`. |
| RNF4 | Los niños acceden sin correo electrónico ni datos personales reales; todos los alias iniciales son ficticios. | Revisión de `app/datos_iniciales.py` y flujos de entrada sin campo de correo. |

## Casos límite

- Actividad creada o actualizada con exactamente 5 preguntas y 3 opciones por pregunta (mínimo válido) frente a 4 preguntas o 2 opciones (rechazo con `422`).
- Respuesta correcta que no coincide exactamente con ninguna de las cadenas en `opciones` (rechazo con `422`).
- Repetición de un nivel ya aprobado obteniendo menos del 80 %: el mejor porcentaje se conserva y el nivel siguiente no se bloquea.
- Niño que repite la misma actividad varias veces: suma todos los tiempos en `tiempo de juego`, pero la actividad solo cuenta una vez en `actividades completadas`.
- Reinicio de la aplicación cuando la tabla `Clase` ya contiene registros: la carga inicial omite cualquier inserción.

## Fuera de alcance

- Actividades interactivas distintas a preguntas de selección múltiple de 3 o 4 opciones, tales como tocar departamentos directamente sobre un mapa de Colombia o arrastrar/relacionar parejas de departamento y capital.
- Ranking público o tabla de comparación competitiva directa visible entre niños.
- Selección o filtrado de regiones naturales específicas por grupo asignadas por el docente.
- Cuentas con correo electrónico, contraseñas o roles administrativos avanzados.

## Criterios de terminado

- Las seis historias (`H1` a `H6`) cuentan con criterios Dado/Cuando/Entonces verificables y alineados con `specs/respuestas-cliente.md`.
- El contrato de datos y la API de actividades cumplen `tests/aceptacion/test_actividades.py` y `tests/aceptacion/test_datos_iniciales.py`.
- `ruff check .` y `python -m pytest -v` pasan al 100 % y el despliegue en Render responde correctamente.

## Dudas abiertas

| Duda | Supuesto |
| --- | --- |
| ¿Puede el niño repetir una actividad ya completada? | Sí. Cada repetición registra su resultado y el progreso conserva el mejor intento sin cerrar niveles ya abiertos. |
| ¿Qué ocurre si el niño abandona un nivel antes de terminarlo? | El intento incompleto no suma aciertos ni desbloqueos y puede reiniciarse sin afectar niveles ya abiertos. |
| ¿Las respuestas correctas e incorrectas de intentos anteriores se conservan al repetir un nivel? | Cada intento comienza sin respuestas anteriores y solo el resultado del intento nuevo participa en el desbloqueo. |
| ¿Cómo se debe comparar a los niños para aplicar la competencia entre ellos? | No habrá ranking público en el MVP; la comparación será solo docente frente a porcentajes individuales. |
| ¿Puede el docente seleccionar regiones para una unidad sin alterar el avance o el acceso a las demás regiones? | La selección de regiones por grupo queda fuera del alcance del MVP; todas las actividades del curso están disponibles en orden de nivel. |
| ¿Qué resultados de confusión debe mostrar el docente: departamento, capital, combinación departamento-capital o todos ellos por intento? | El docente verá el mejor porcentaje por nivel, el tiempo total de juego y las actividades completadas sin repetir; el desglose específico por departamento/capital queda sujeto a validación posterior. |
