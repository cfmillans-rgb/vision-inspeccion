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

  const caso = document.querySelector(".p-caso");
  if (caso) {
    const foto = caso.querySelector(".p-caso__foto img"), pie = caso.querySelector("figcaption");
    const botones = Array.from(caso.querySelectorAll("[data-foto]"));
    botones.forEach(b => b.addEventListener("click", () => {
      foto.src = b.dataset.foto;
      foto.alt = pie.textContent = b.dataset.pie;
      botones.forEach(x => x.setAttribute("aria-pressed", String(x === b)));
    }));
    caso.classList.add("is-vivo");
  }
})();
