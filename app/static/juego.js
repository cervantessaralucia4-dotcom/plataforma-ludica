// Lógica del juego interactivo: carga preguntas, evalúa cada respuesta y registra el intento.

(function () {
  const zona = document.getElementById("zona-juego");
  if (!zona) return;

  const actividadId = Number(zona.dataset.actividadId);
  const actividadOrden = Number(zona.dataset.actividadOrden || "1");
  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  let nivelesAntes = [];
  const inicioMs = Date.now();

  function mostrarError(mensaje) {
    zona.innerHTML = `<p class="alerta alerta-error">${mensaje}</p>`;
  }

  function mostrarPregunta() {
    const pregunta = preguntas[indice];
    zona.innerHTML = "";

    const contador = document.createElement("p");
    contador.className = "ayuda";
    contador.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;

    const enunciado = document.createElement("h2");
    enunciado.className = "enunciado-pregunta";
    enunciado.textContent = pregunta.enunciado;

    const opcionesDiv = document.createElement("div");
    opcionesDiv.className = "lista-opciones";

    const feedback = document.createElement("p");
    feedback.className = "alerta";
    feedback.hidden = true;

    const btnSiguiente = document.createElement("button");
    btnSiguiente.type = "button";
    btnSiguiente.className = "boton boton-principal";
    btnSiguiente.textContent =
      indice + 1 < preguntas.length ? "Siguiente pregunta" : "Ver resultado";
    btnSiguiente.hidden = true;

    pregunta.opciones.forEach((opcion) => {
      const boton = document.createElement("button");
      boton.type = "button";
      boton.className = "boton opcion-respuesta";
      boton.textContent = opcion;
      boton.addEventListener("click", async () => {
        opcionesDiv.querySelectorAll("button").forEach((b) => {
          b.disabled = true;
        });
        await enviarRespuesta(pregunta.id, opcion, feedback, btnSiguiente);
      });
      opcionesDiv.appendChild(boton);
    });

    btnSiguiente.addEventListener("click", async () => {
      indice += 1;
      if (indice < preguntas.length) {
        mostrarPregunta();
      } else {
        await finalizarActividad();
      }
    });

    zona.append(contador, enunciado, opcionesDiv, feedback, btnSiguiente);
  }

  async function enviarRespuesta(preguntaId, respuesta, feedback, btnSiguiente) {
    try {
      const res = await fetch(`/api/actividades/${actividadId}/respuestas`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ pregunta_id: preguntaId, respuesta }),
      });
      if (!res.ok) {
        mostrarError("No se pudo revisar tu respuesta.");
        return;
      }
      const datos = await res.json();
      feedback.hidden = false;
      if (datos.correcta) {
        aciertos += 1;
        feedback.className = "alerta alerta-ok";
        feedback.textContent = "¡Muy bien!";
      } else {
        feedback.className = "alerta alerta-error";
        feedback.textContent = `La respuesta correcta es: ${datos.respuesta_correcta}`;
      }
      btnSiguiente.hidden = false;
    } catch (_err) {
      mostrarError("Error de conexión al validar la respuesta.");
    }
  }

  async function finalizarActividad() {
    const duracionSegundos = Math.max(1, Math.round((Date.now() - inicioMs) / 1000));
    try {
      const res = await fetch("/api/intentos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          actividad_id: actividadId,
          aciertos,
          total: preguntas.length,
          duracion_segundos: duracionSegundos,
        }),
      });
      if (!res.ok) {
        mostrarError("No se pudo guardar tu intento.");
        return;
      }
      const intento = await res.json();
      let mensajeNivel = "";
      try {
        const resProg = await fetch("/api/progreso");
        if (resProg.ok) {
          const prog = await resProg.json();
          const nivelesDespues = prog.niveles_abiertos || [];
          const seAbrioNuevo = nivelesDespues.some((n) => !nivelesAntes.includes(n));
          if (seAbrioNuevo) {
            mensajeNivel = `<p class="alerta alerta-ok">¡Felicitaciones! Desbloqueaste el nivel ${actividadOrden + 1}.</p>`;
          } else if (intento.porcentaje < 80) {
            mensajeNivel = `<p class="ayuda">Alcanza al menos 80 % de aciertos para desbloquear el siguiente nivel.</p>`;
          }
        }
      } catch (_err) {
        // Ignorar si falla la consulta auxiliar de progreso.
      }
      zona.innerHTML = `
        <div class="resumen-intento">
          <h2>¡Actividad terminada!</h2>
          <p class="puntaje">Lograste <strong>${intento.aciertos}</strong> de <strong>${intento.total}</strong> aciertos (${intento.porcentaje} %).</p>
          ${mensajeNivel}
          <a class="boton boton-principal" href="/juego">Elegir otra actividad</a>
        </div>
      `;
    } catch (_err) {
      mostrarError("Error de conexión al guardar tu intento.");
    }
  }

  async function iniciar() {
    try {
      try {
        const resProg = await fetch("/api/progreso");
        if (resProg.ok) {
          const prog = await resProg.json();
          nivelesAntes = prog.niveles_abiertos || [];
        }
      } catch (_err) {
        nivelesAntes = [];
      }
      const res = await fetch(`/api/actividades/${actividadId}/jugar`);
      if (!res.ok) {
        mostrarError("No se pudieron cargar las preguntas.");
        return;
      }
      const datos = await res.json();
      preguntas = datos.preguntas || [];
      if (preguntas.length === 0) {
        mostrarError("Esta actividad aún no tiene preguntas.");
        return;
      }
      mostrarPregunta();
    } catch (_err) {
      mostrarError("Error de conexión al cargar la actividad.");
    }
  }

  iniciar();
})();
