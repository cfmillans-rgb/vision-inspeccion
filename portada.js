/* Visión Inspección - portada.js
   Solo la portada: el edificio en corte con sus partes y las fotos del caso real.
   Sin JavaScript se ven las cinco partes, una debajo de otra. */
(function () {
  const partes = document.querySelector("[data-partes]");
  const corte = document.querySelector(".p-corte");
  if (partes && corte) {
    const tabs = Array.from(partes.querySelectorAll('[role="tab"]'));
    const paneles = Array.from(partes.querySelectorAll('[role="tabpanel"]'));
    const puntos = Array.from(corte.querySelectorAll(".p-pt"));
    const ruta = corte.querySelector(".p-ruta");
    const cable = corte.querySelector(".p-cable");
    const ojo = corte.querySelector(".p-ojo");
    const quieto = window.matchMedia("(prefers-reduced-motion: reduce)");
    const largo = ruta.getTotalLength();
    // Distancia sobre la tubería donde se detiene la cámara en cada parte; el dren termina en x = 90
    const paradas = [0, 292, 498, largo - (698 - 90) - 10, largo - (430 - 90)];
    let pos = 0, cuadro = 0;

    const pintar = d => {
      pos = d;
      const p = ruta.getPointAtLength(d);
      ojo.setAttribute("transform", `translate(${p.x} ${p.y})`);
      cable.style.strokeDashoffset = largo - d;
    };
    const mover = hasta => {
      cancelAnimationFrame(cuadro);
      if (quieto.matches) { pintar(hasta); return; }
      const desde = pos, inicio = performance.now();
      const paso = t => {
        const u = Math.min(1, Math.max(0, (t - inicio) / 1300));
        const suave = u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);
        pintar(desde + (hasta - desde) * suave);
        if (u < 1) cuadro = requestAnimationFrame(paso);
      };
      cuadro = requestAnimationFrame(paso);
    };
    const elegir = n => {
      tabs.forEach((t, i) => { t.setAttribute("aria-selected", String(i === n)); t.tabIndex = i === n ? 0 : -1; });
      paneles.forEach((p, i) => p.classList.toggle("is-activa", i === n));
      puntos.forEach((p, i) => p.classList.toggle("is-activo", i === n));
      mover(paradas[n]);
    };

    tabs.forEach((t, i) => t.addEventListener("click", () => elegir(i)));
    puntos.forEach((p, i) => p.addEventListener("click", () => elegir(i)));
    tabs[0].parentElement.addEventListener("keydown", e => {
      const ultimo = tabs.length - 1, i = tabs.indexOf(document.activeElement);
      const n = { ArrowRight: i === ultimo ? 0 : i + 1, ArrowLeft: i ? i - 1 : ultimo, Home: 0, End: ultimo }[e.key];
      if (n === undefined || i < 0) return;
      e.preventDefault();
      elegir(n);
      tabs[n].focus();
    });

    // En pantallas angostas el dibujo se recorta al edificio
    const angosta = window.matchMedia("(max-width: 1080px)");
    const encuadrar = () => corte.setAttribute("viewBox", angosta.matches ? "400 40 860 840" : "0 0 1440 900");
    angosta.addEventListener("change", encuadrar);
    encuadrar();

    cable.style.strokeDasharray = largo;
    partes.classList.add("is-vivo");
    pintar(0);
    elegir(1);
  }

  // Fotos del caso real: rotan cada 4 segundos, solo mientras se ven en pantalla
  const caso = document.querySelector("[data-fotos]");
  if (caso) {
    const rueda = caso.querySelector(".p-fotos__rueda");
    const fotos = Array.from(rueda.querySelectorAll("figure"));
    const nombres = caso.querySelector(".p-fotos__nombres");
    const pausa = caso.querySelector(".p-fotos__pausa");
    const menos = window.matchMedia("(prefers-reduced-motion: reduce)");
    let actual = 0, quieto = menos.matches, encima = false, tocando = false, visible = false, reloj = 0, fin = 0;

    const botones = fotos.map((f, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = f.querySelector("figcaption").textContent;
      b.addEventListener("click", () => { ir(i); contar(); });
      nombres.appendChild(b);
      return b;
    });
    const marcar = () => {
      fotos.forEach((f, i) => f.classList.toggle("is-activa", i === actual));
      botones.forEach((b, i) => b.setAttribute("aria-current", String(i === actual)));
    };
    const desliza = () => rueda.scrollWidth > rueda.clientWidth + 1;
    const ir = n => {
      actual = (n + fotos.length) % fotos.length;
      marcar();
      if (desliza()) rueda.scrollTo({ left: actual * rueda.clientWidth, behavior: menos.matches ? "auto" : "smooth" });
    };
    const contar = () => {
      clearInterval(reloj);
      if (!quieto && visible) reloj = setInterval(() => { if (!encima && !tocando) ir(actual + 1); }, 4000);
    };
    const rotular = () => {
      caso.classList.toggle("is-quieto", quieto);
      pausa.querySelector("span").textContent = quieto ? "Seguir" : "Pausar";
    };

    rueda.addEventListener("scroll", () => {
      clearTimeout(fin);
      fin = setTimeout(() => {
        if (!desliza()) return;
        actual = Math.round(rueda.scrollLeft / rueda.clientWidth);
        marcar();
      }, 120);
    }, { passive: true });
    rueda.addEventListener("touchstart", () => { tocando = true; }, { passive: true });
    ["touchend", "touchcancel"].forEach(e => rueda.addEventListener(e, () => { tocando = false; contar(); }));
    rueda.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") encima = true; });
    rueda.addEventListener("pointerleave", () => { encima = false; });
    rueda.addEventListener("keydown", e => {
      const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!d) return;
      e.preventDefault();
      ir(actual + d);
      contar();
    });
    pausa.addEventListener("click", () => { quieto = !quieto; rotular(); contar(); });
    // Al girar el teléfono, la foto actual vuelve a su lugar
    let ancho = window.innerWidth;
    window.addEventListener("resize", () => {
      if (window.innerWidth === ancho) return;
      ancho = window.innerWidth;
      rueda.scrollLeft = desliza() ? actual * rueda.clientWidth : 0;
    });

    new IntersectionObserver(([v]) => {
      visible = v.isIntersecting;
      if (visible) fotos.forEach(f => { f.querySelector("img").loading = "eager"; });
      contar();
    }, { threshold: 0.4 }).observe(rueda);

    caso.classList.add("is-vivo");
    pausa.hidden = false;
    rotular();
    marcar();
  }
})();
