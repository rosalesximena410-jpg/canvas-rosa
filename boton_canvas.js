// ============================================
//   BOTÓN "🌸 Actualizar Canvas Rosa"
//   Se usa como marcador del navegador estando dentro de Canvas.
//   Lee SOLO tu información (cursos, rubros, tareas, entregas,
//   notas y anuncios) con tu propia sesión, y la manda a tu app.
//   No cambia nada en Canvas y no guarda tu contraseña.
//   Importante: sin comentarios al final de las líneas.
// ============================================
(async function () {
  var APP = "__DIRECCION_APP__";
  var FICHA = "__FICHA__";
  var LIMITE_ENLACE = 7000;
  var ventana = window.open("", "_blank");
  function aviso(texto) {
    var caja = document.getElementById("canvas-rosa-aviso");
    if (!caja) {
      caja = document.createElement("div");
      caja.id = "canvas-rosa-aviso";
      caja.style.cssText = "position:fixed;z-index:999999;top:16px;right:16px;max-width:360px;background:#E0457B;color:white;font:600 15px system-ui,sans-serif;padding:14px 18px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.25)";
      document.body.appendChild(caja);
    }
    caja.textContent = texto;
    return caja;
  }
  function siguiente(cabecera) {
    if (!cabecera) { return null; }
    var partes = cabecera.split(",");
    for (var i = 0; i < partes.length; i++) {
      var m = partes[i].match(/<([^>]+)>\s*;\s*rel="next"/);
      if (m) { return m[1]; }
    }
    return null;
  }
  async function pedir(url) {
    var juntos = [];
    while (url) {
      var r = await fetch(url, { credentials: "same-origin", headers: { Accept: "application/json" } });
      if (!r.ok) { throw new Error("Canvas respondió " + r.status); }
      var texto = (await r.text()).replace(/^while\(1\);/, "");
      var d = JSON.parse(texto);
      if (!Array.isArray(d)) { return d; }
      juntos = juntos.concat(d);
      url = siguiente(r.headers.get("Link"));
    }
    return juntos;
  }
  function soloTexto(html) {
    if (!html) { return ""; }
    var doc = new DOMParser().parseFromString(html, "text/html");
    return (doc.body.textContent || "").replace(/\s+/g, " ").trim().slice(0, 300);
  }
  async function comprimir(texto) {
    var flujo = new Blob([texto]).stream().pipeThrough(new CompressionStream("gzip"));
    var bytes = new Uint8Array(await new Response(flujo).arrayBuffer());
    var binario = "";
    for (var i = 0; i < bytes.length; i += 8192) {
      binario += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
    }
    return btoa(binario).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }
  function irA(url) {
    if (ventana && !ventana.closed) { ventana.location.href = url; } else { window.location.href = url; }
  }
  try {
    if (ventana) { ventana.document.write("<p style='font:600 18px system-ui;color:#E0457B;padding:24px'>🌸 Leyendo tu Canvas... Si te pide copiar, vuelve a la pestaña de Canvas.</p>"); }
    aviso("🌸 Leyendo tu Canvas...");
    var cursosCrudos = await pedir("/api/v1/courses?enrollment_state=active&include[]=total_scores&per_page=100");
    var cursos = [];
    var grupos = {};
    for (var i = 0; i < cursosCrudos.length; i++) {
      var c = cursosCrudos[i];
      if (!c || !c.name) { continue; }
      aviso("🌸 Leyendo " + c.name + "...");
      var inscripciones = (c.enrollments || []).map(function (e) { return { computed_current_score: e.computed_current_score }; });
      cursos.push({ id: c.id, name: c.name, course_code: c.course_code, apply_assignment_group_weights: !!c.apply_assignment_group_weights, enrollments: inscripciones });
      try {
        var gs = await pedir("/api/v1/courses/" + c.id + "/assignment_groups?include[]=assignments&include[]=submission&per_page=100");
        grupos[c.id] = gs.map(function (g) {
          return {
            id: g.id, name: g.name, group_weight: g.group_weight,
            assignments: (g.assignments || []).filter(function (a) { return a.published !== false; }).map(function (a) {
              var s = a.submission || null;
              return {
                id: a.id, name: a.name, due_at: a.due_at, points_possible: a.points_possible,
                omit_from_final_grade: !!a.omit_from_final_grade,
                submission: s ? { score: s.score, workflow_state: s.workflow_state, submitted_at: s.submitted_at, missing: !!s.missing, excused: !!s.excused, late: !!s.late } : null
              };
            })
          };
        });
      } catch (e) {
        grupos[c.id] = [];
      }
    }
    var anuncios = [];
    if (cursos.length) {
      var desde = new Date(Date.now() - 21 * 86400000).toISOString().slice(0, 10);
      var contextos = cursos.map(function (c) { return "context_codes[]=course_" + c.id; }).join("&");
      try {
        var crudos = await pedir("/api/v1/announcements?per_page=50&start_date=" + desde + "&" + contextos);
        anuncios = crudos.slice(0, 40).map(function (a) {
          return { id: a.id, title: a.title, message: soloTexto(a.message), posted_at: a.posted_at, context_code: a.context_code, author: { display_name: (a.author || {}).display_name || "" } };
        });
      } catch (e) {
        anuncios = [];
      }
    }
    var datos = { v: 1, fecha: new Date().toISOString(), base: location.origin, cursos: cursos, grupos: grupos, anuncios: anuncios };
    var paquete = await comprimir(JSON.stringify(datos));
    var acceso = FICHA ? "k=" + FICHA + "&" : "";
    if (paquete.length <= LIMITE_ENLACE) {
      aviso("🌸 ¡Listo! Abriendo tu app...");
      irA(APP + "?" + acceso + "datos=" + paquete);
      return;
    }
    var caja = aviso("");
    caja.innerHTML = "";
    var titulo = document.createElement("div");
    titulo.textContent = "🌸 ¡Listo! Tus datos son muchos para un enlace. Toca Copiar y pégalos en tu app.";
    var area = document.createElement("textarea");
    area.value = "CANVASROSA:" + paquete;
    area.readOnly = true;
    area.style.cssText = "width:100%;height:70px;margin:10px 0;border-radius:10px;border:none;font-size:11px";
    var boton = document.createElement("button");
    boton.textContent = "📋 Copiar y abrir mi app";
    boton.style.cssText = "background:white;color:#E0457B;border:none;border-radius:999px;padding:8px 16px;font:700 15px system-ui;cursor:pointer";
    boton.onclick = async function () {
      area.select();
      try { await navigator.clipboard.writeText(area.value); } catch (e) { document.execCommand("copy"); }
      boton.textContent = "✓ Copiado";
      irA(APP + "?" + acceso + "pegar=1");
    };
    caja.appendChild(titulo);
    caja.appendChild(area);
    caja.appendChild(boton);
  } catch (error) {
    if (ventana && !ventana.closed) { ventana.close(); }
    var mensaje = String(error && error.message || error);
    if (mensaje.indexOf("401") >= 0 || mensaje.indexOf("JSON") >= 0) {
      alert("🌸 Abre Canvas e inicia sesión primero, y vuelve a tocar el botón.");
    } else {
      alert("🌸 No pude leer tu Canvas: " + mensaje);
    }
    var vieja = document.getElementById("canvas-rosa-aviso");
    if (vieja) { vieja.remove(); }
  }
})();
