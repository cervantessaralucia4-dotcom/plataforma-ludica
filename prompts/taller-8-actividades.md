# Taller 8: especificación, modelo de datos y actividades

Curso: Geografía de Colombia. Mecánica: Niveles.

## Especificación

**Objetivo:** redactar `specs/spec.md` con las seis historias del MVP y copiar `specs/respuestas-cliente.md` para la mecánica Niveles.

**Herramienta y modelo:** Antigravity (Gemini 4 Hydrogen High).

**Prompt:**

```markdown
## Rol
Actúa como analista de requisitos de software.

## Objetivo
Redactar en specs/spec.md la especificación del MVP de la plataforma, con la estructura que ya tiene ese archivo.

## Contexto
Lee AGENTS.md, specs/encargo.md, specs/ficha-mecanica.md, specs/dudas-encargo.md y specs/respuestas-cliente.md. Cuando una respuesta del cliente contradiga un supuesto de dudas-encargo.md, prevalece la respuesta del cliente.

## Restricciones
- Incluye exactamente estas seis historias de usuario:
  H1. El docente gestiona las actividades del curso.
  H2. La plataforma inicia con contenido del curso.
  H3. El niño entra con el código de la clase, su alias y un avatar.
  H4. El niño resuelve una actividad y sabe de inmediato si acertó.
  H5. La plataforma aplica la regla de la mecánica.
  H6. El docente consulta el progreso de cada niño.
- Cada historia tiene al menos dos criterios Dado/Cuando/Entonces, con los valores exactos de specs/respuestas-cliente.md.
- Todas las actividades son preguntas con 3 o 4 opciones y una respuesta correcta. Los demás tipos de actividad del encargo van en la sección Fuera de alcance.
- Las dudas que no responde el cliente van en Dudas abiertas, con el supuesto de dudas-encargo.md.
- No agregues funcionalidades que no estén en los documentos.
- En la tabla de Dudas abiertas, la columna Respuesta del cliente se renombra como Supuesto, porque esas dudas no tienen respuesta del cliente.
- Modifica solo specs/spec.md.

## Formato de salida
Antes de escribir, muestra la lista de historias con sus criterios resumidos en una línea cada uno y espera mi aprobación.

## Ejemplo
H5. Como niño, quiero que cada actividad funcione como un nivel y desbloquear el siguiente al alcanzar 80 % de aciertos, para avanzar en el curso.
- Dado que las actividades tienen un campo orden, cuando el niño entra por primera vez, entonces el nivel 1 está siempre abierto.
- Dado que el niño obtiene 4 de 5 aciertos (80 %), cuando termina el nivel, entonces se desbloquea el siguiente nivel.

## Criterio de éxito
Las seis historias tienen al menos dos criterios cada una y ningún criterio usa términos vagos como rápido, fácil o adecuado.
```

**Resultado:** Se creó `specs/respuestas-cliente.md` a partir de `respuestas-cliente-niveles.md` y se redactó `specs/spec.md` con las 6 historias (H1–H6), los criterios Dado/Cuando/Entonces con los valores exactos de Niveles (80 %, 4 de 5 aciertos, no se vuelve a cerrar, 6 avatares), las actividades de mapa/relacionar en *Fuera de alcance* y las dudas no respondidas en *Dudas abiertas* con columna `Supuesto`. No hubo correcciones pendientes tras la aprobación del plan.
