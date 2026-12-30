#!/usr/bin/env python3
"""
Generador reutilizable de Tablero Editorial Interactivo (estilo Folio · Tema Morado)
====================================================================================
Edita únicamente el diccionario `CONFIG` abajo y ejecuta:
    python3 generar_dashboard_folio.py

Generará un archivo HTML autónomo (por defecto `dashboard_generado.html`) con:
- Paleta editorial morado oscuro + acentos semánticos (personalizable)
- Encabezados lineales a 100% de ancho + franja de 4 KPIs
- Forest Plot interactivo (sin promedio global) + tabla ordenable sincronizada
- Matriz Waffle 10x10 interactiva con filtros y KPI gigante
- Gráfico Dumbbell Pre vs. Post reordenable y filtrable por cohorte
- Gráfico de barras longitudinales con trama diagonal para n.s.*
- Galería visual con filtro por categoría y tratamiento de color armonizado
- Tooltips flotantes que siguen el cursor + tablas desplegables ("Mostrar tabla de datos ↓")
"""

import json
from pathlib import Path

# ============================================================================
# 1. CONFIGURACIÓN EDITABLE (Cambia aquí tus textos, colores y datos)
# ============================================================================
CONFIG = {
    "output_file": "dashboard_generado.html",
    "page_title": "Mi Tablero Editorial Interactivo",
    "brand_prefix": "folio",
    "brand_subtitle": "Historia Visual Interactiva",
    "topbar_meta": "4 ESTUDIOS · 9 ACTIVIDADES REALES",

    # Paleta de colores (cambia estos códigos hex para otro tema)
    "theme": {
        "bg_main": "#4B2862",
        "bg_deep": "#3B1E4F",
        "bg_panel": "#532D6D",
        "bg_panel_hover": "#5E357B",
        "ink": "#FAF5FF",
        "ink_muted": "#DFCFF0",
        "teal": "#2DD4BF",      # Mejora / Positivo
        "coral": "#FB923C",     # Deterioro / Negativo
        "lavender": "#C084FC",  # Control / Neutro
    },

    # Sección 01: Encabezado lineal + 4 KPIs
    "hero": {
        "kicker": "01 — El punto clave",
        "title": "¿De verdad todas las pantallas hacen mal a la mente?",
        "paragraphs": [
            "Solemos escuchar que «pasar mucho tiempo frente a una pantalla» daña la concentración. Pero al revisar cuatro estudios científicos recientes, el resultado es mucho más claro: <strong>no importa solo cuánto tiempo miras una pantalla, sino qué haces en ella.</strong>",
            "Un videojuego que te obliga a pensar y resolver retos no afecta al cerebro igual que deslizar videos cortos sin parar durante 10 minutos."
        ],
        "kpis": [
            {"num": "+0.36", "color": "var(--teal)", "label": "<strong>Lo que más ayudó:</strong> jugar Super Mario 2D durante 8 semanas mejoró la atención."},
            {"num": "−1.62", "color": "var(--coral)", "label": "<strong>Lo que más distrajo:</strong> solo 10 minutos de TikTok afectaron la memoria de tareas pendientes."},
            {"num": "1 de 4", "color": "var(--lavender)", "label": "<strong>Lo difícil de desconectar:</strong> solo el 25.5% logró estar 10 días sin internet en el celular."},
            {"num": "9,855", "color": "var(--ink)", "label": "<strong>A largo plazo (2 años):</strong> solo los videojuegos se asociaron a una ligera mejora en inteligencia."},
        ],
    },

    # Datos del Forest Plot (Sección 02)
    "forest_data": [
        {"id": "item1", "label": "Super Mario 2D (8 sem)", "estudio": "Becker 2024", "dominio": "Atención", "d": 0.36, "low": 0.07, "high": 0.66, "n": 40, "tipo": "Mejora",
         "img": "assets/img/mario_2d.jpg", "fallback": "assets/img/mario_2d.jpg",
         "plain": "Mayor mejora en atención sostenida.", "note": "Jugar 8 semanas mejoró de forma clara la capacidad de mantener la atención."},
        {"id": "item2", "label": "TikTok 10 min (videos cortos)", "estudio": "Chiossi 2023", "dominio": "Memoria", "d": -1.62, "low": -2.35, "high": -0.89, "n": 15, "tipo": "Deterioro",
         "img": "https://unsplash.com/photos/lUE6vAPx9tI/download?force=true&w=400", "fallback": "assets/img/tiktok.jpg",
         "plain": "Fuerte distracción inmediata.", "note": "Solo 10 minutos de videos cortos rápidos perjudicaron mucho el recordar tareas pendientes."},
    ],

    # Datos del Waffle 10x10 (Sección 03) — deben sumar 100 cuadros
    "waffle": {
        "completed_cells": 26,  # Verde (teal)
        "installed_cells": 31,  # Trama lavanda
        "dropped_cells": 43,    # Gris tenue
        "info": {
            "all": {"kpi": "25.5%", "color": "#2DD4BF", "desc": "<strong>119 de 467 personas</strong> lograron mantener bloqueado el internet móvil al menos 10 de los 14 días."},
            "completed": {"kpi": "25.5%", "color": "#2DD4BF", "desc": "<strong>119 personas</strong> cumplieron el reto (≥10 de 14 días)."},
            "installed": {"kpi": "31.5%", "color": "#C084FC", "desc": "<strong>147 personas</strong> instalaron el bloqueo pero abandonaron antes de 10 días."},
            "dropped": {"kpi": "43.0%", "color": "#FB923C", "desc": "<strong>201 personas</strong> se inscribieron pero nunca instalaron el bloqueo."},
        },
    },

    # Datos del Dumbbell Pre vs Post (Sección 04)
    "dumbbell_data": [
        {"id": "d1", "label": "Sanos · Mario 2D", "cohorte": "Sanos", "pre": 47.4, "post": 52.5, "delta": 5.1, "tipo": "Mejora", "img": "assets/img/mario_2d.jpg", "fallback": "assets/img/mario_2d.jpg"},
        {"id": "d2", "label": "Clínicos · Kindle", "cohorte": "Clínicos", "pre": 38.7, "post": 37.2, "delta": -1.5, "tipo": "Deterioro", "img": "https://unsplash.com/photos/PkyL3p9Kx8c/download?force=true&w=400", "fallback": "assets/img/kindle.jpg"},
    ],

    # Datos Longitudinales (Sección 05)
    "abcd_data": [
        {"id": "videojuegos", "label": "Videojuegos", "estudio": "Sauce 2022", "dominio": "Inteligencia (2 años)", "beta": 0.17, "sig": "Significativo", "tipo": "Mejora", "n": 9855,
         "img": "https://unsplash.com/photos/X6QffKLwyoQ/download?force=true&w=400", "fallback": "assets/img/videojuegos.jpg",
         "plain": "Pequeño aumento real a 2 años.", "note": "Única actividad con asociación positiva comprobada tras considerar el entorno familiar."},
        {"id": "videos_tv", "label": "Videos / TV (n.s.*)", "estudio": "Sauce 2022", "dominio": "Inteligencia (2 años)", "beta": 0.12, "sig": "No sig. tras ajuste*", "tipo": "Control/Neutro", "n": 9855,
         "img": "https://unsplash.com/photos/ngMtsE5r9eI/download?force=true&w=400", "fallback": "assets/img/videos_tv.jpg",
         "plain": "Sin efecto al ajustar por familia.", "note": "*Deja de ser significativo cuando se toma en cuenta la educación de los padres."},
        {"id": "redes", "label": "Redes sociales (n.s.)", "estudio": "Sauce 2022", "dominio": "Inteligencia (2 años)", "beta": -0.07, "sig": "No significativo", "tipo": "Control/Neutro", "n": 9855,
         "img": "https://unsplash.com/photos/Tk9m_HP4rgQ/download?force=true&w=400", "fallback": "assets/img/redes_sociales.jpg",
         "plain": "Sin efecto comprobado a 2 años.", "note": "No mostró un cambio estadísticamente significativo tras 2 años."},
    ],
}


# ============================================================================
# 2. MOTOR DE GENERACIÓN HTML (No necesitas editar debajo de esta línea)
# ============================================================================
def build_html(cfg: dict) -> str:
    t = cfg["theme"]
    hero_ps = "\n        ".join(
        f'<p class="lead"{" style=\"margin-top:12px;\"" if i > 0 else ""}>{p}</p>'
        for i, p in enumerate(cfg["hero"]["paragraphs"])
    )
    kpi_cells = "\n        ".join(
        f'<div class="kpi-cell"><div class="kpi-num" style="color:{k["color"]};">{k["num"]}</div><div class="kpi-lbl">{k["label"]}</div></div>'
        for k in cfg["hero"]["kpis"]
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{cfg["page_title"]}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {{
      --bg-main: {t["bg_main"]};
      --bg-deep: {t["bg_deep"]};
      --bg-panel: {t["bg_panel"]};
      --bg-panel-hover: {t["bg_panel_hover"]};
      --border: rgba(233, 213, 255, 0.24);
      --border-strong: rgba(250, 245, 255, 0.55);
      --ink: {t["ink"]};
      --ink-muted: {t["ink_muted"]};
      --teal: {t["teal"]};
      --coral: {t["coral"]};
      --lavender: {t["lavender"]};
      --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{ background: var(--bg-main); color: var(--ink); font-family: var(--font-sans); line-height: 1.55; -webkit-font-smoothing: antialiased; }}
    .topbar {{ position: sticky; top: 0; z-index: 40; background: rgba(59, 30, 79, 0.94); backdrop-filter: blur(10px); border-bottom: 1px solid var(--border); padding: 12px 28px; display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }}
    .topbar-brand {{ font-size: 0.95rem; font-weight: 700; }}
    .topbar-brand span {{ font-weight: 400; color: var(--ink-muted); margin-left: 8px; padding-left: 10px; border-left: 1px solid var(--border); }}
    .topbar-meta {{ font-family: var(--font-mono); font-size: 0.72rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink-muted); }}
    .container {{ max-width: 1240px; margin: 0 auto; padding: 0 28px 80px; }}
    .spread {{ padding: 54px 0; border-bottom: 1px solid var(--border); }}
    .spread-grid {{ display: grid; grid-template-columns: 1fr 1.32fr; gap: 44px; align-items: start; }}
    .spread-grid.reverse {{ grid-template-columns: 1.32fr 1fr; }}
    .hero-linear {{ max-width: 100%; }}
    @media (max-width: 960px) {{ .spread-grid, .spread-grid.reverse {{ grid-template-columns: 1fr; gap: 28px; }} }}
    .sec-kicker {{ font-family: var(--font-mono); font-size: 0.74rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--lavender); margin-bottom: 12px; }}
    .hero-title {{ font-size: clamp(2.2rem, 4.2vw, 3.4rem); font-weight: 800; line-height: 1.07; letter-spacing: -0.03em; margin-bottom: 18px; }}
    .sec-title {{ font-size: clamp(1.55rem, 2.5vw, 2.15rem); font-weight: 700; line-height: 1.14; letter-spacing: -0.025em; margin-bottom: 16px; }}
    .hairline {{ height: 1px; background: var(--border-strong); margin: 18px 0; }}
    .lead {{ font-size: 1.02rem; color: var(--ink-muted); max-width: 100%; }}
    .lead strong {{ color: var(--ink); }}
    .photo-frame {{ position: relative; overflow: hidden; border-radius: 6px; flex-shrink: 0; background: #2C153B; border: 1px solid var(--border-strong); }}
    .photo-frame::after {{ content: ""; position: absolute; inset: 0; background: linear-gradient(135deg, rgba(75, 40, 98, 0.42), rgba(192, 132, 252, 0.18)); mix-blend-mode: color; pointer-events: none; transition: opacity 0.25s ease; }}
    .photo-frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; filter: saturate(0.82) contrast(1.06) brightness(0.92); transition: transform 0.25s ease, filter 0.25s ease; }}
    .stim-card:hover .photo-frame::after {{ opacity: 0.45; }}
    .stim-card:hover .photo-frame img {{ transform: scale(1.06); filter: saturate(0.98) contrast(1.08) brightness(0.98); }}
    .kpi-strip {{ display: grid; grid-template-columns: repeat(4, 1fr); border-top: 1px solid var(--border-strong); border-bottom: 1px solid var(--border); margin-top: 38px; }}
    @media (max-width: 780px) {{ .kpi-strip {{ grid-template-columns: repeat(2, 1fr); }} }}
    .kpi-cell {{ padding: 20px 18px; border-right: 1px solid var(--border); transition: background 0.2s ease; }}
    .kpi-cell:last-child {{ border-right: none; }}
    .kpi-cell:hover {{ background: rgba(255, 255, 255, 0.04); }}
    .kpi-num {{ font-size: clamp(1.85rem, 2.8vw, 2.55rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.05; }}
    .kpi-lbl {{ font-size: 0.84rem; color: var(--ink-muted); margin-top: 6px; }}
    .kpi-lbl strong {{ color: var(--ink); }}
    .seg-bar {{ display: inline-flex; flex-wrap: wrap; border: 1px solid var(--border-strong); background: var(--bg-deep); margin-bottom: 18px; }}
    .seg-btn {{ appearance: none; border: none; border-right: 1px solid var(--border); background: transparent; color: var(--ink-muted); font-family: var(--font-sans); font-size: 0.8rem; font-weight: 600; padding: 8px 14px; cursor: pointer; }}
    .seg-btn:last-child {{ border-right: none; }}
    .seg-btn.active {{ background: var(--ink); color: var(--bg-deep); }}
    .controls-row {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 16px; }}
    .chart-panel {{ background: var(--bg-panel); border: 1px solid var(--border); padding: 22px 24px; }}
    .chart-heading {{ font-size: 1.04rem; font-weight: 700; margin-bottom: 4px; }}
    .chart-sub {{ font-size: 0.84rem; color: var(--ink-muted); margin-bottom: 16px; }}
    .fig-footer {{ margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--border); }}
    .fig-id {{ font-family: var(--font-mono); font-size: 0.7rem; letter-spacing: 0.08em; color: var(--lavender); margin-bottom: 4px; }}
    .fig-cap {{ font-size: 0.82rem; color: var(--ink-muted); margin-bottom: 10px; }}
    .table-toggle {{ appearance: none; background: transparent; border: 1px solid var(--border-strong); color: var(--ink); font-size: 0.78rem; font-weight: 600; padding: 6px 12px; cursor: pointer; }}
    .table-toggle:hover {{ background: var(--ink); color: var(--bg-deep); }}
    .data-table-wrap {{ display: none; margin-top: 12px; overflow-x: auto; }}
    .data-table-wrap.open {{ display: block; }}
    table.folio-table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
    table.folio-table th {{ text-align: left; padding: 9px 10px; border-top: 1px solid var(--border-strong); border-bottom: 1px solid var(--border-strong); color: var(--ink-muted); cursor: pointer; }}
    table.folio-table td {{ padding: 9px 10px; border-bottom: 1px solid var(--border); }}
    table.folio-table tbody tr:hover, table.folio-table tbody tr.highlighted {{ background: rgba(250, 245, 255, 0.1); }}
    .stimulus-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
    @media (max-width: 860px) {{ .stimulus-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
    .stim-card {{ background: var(--bg-deep); border: 1px solid var(--border); padding: 12px; display: flex; align-items: center; gap: 14px; cursor: pointer; transition: transform 0.2s ease, opacity 0.2s ease; }}
    .stim-card:hover {{ transform: translateY(-3px); border-color: var(--ink); background: var(--bg-panel-hover); }}
    .stim-card.muted {{ opacity: 0.3; }}
    .stim-title {{ font-size: 0.9rem; font-weight: 700; }}
    .stim-plain {{ font-size: 0.78rem; color: var(--ink-muted); margin-top: 2px; }}
    .stim-metric {{ font-family: var(--font-mono); font-size: 0.74rem; margin-top: 4px; font-weight: 600; }}
    .waffle-layout {{ display: grid; grid-template-columns: auto 1fr; gap: 28px; align-items: center; }}
    .waffle-grid {{ display: grid; grid-template-columns: repeat(10, 20px); gap: 4px; }}
    .waffle-cell {{ width: 20px; height: 20px; border: 1px solid rgba(250,245,255,0.25); cursor: pointer; transition: transform 0.18s ease, opacity 0.2s ease; }}
    .waffle-cell:hover {{ transform: scale(1.22); }}
    .waffle-cell.completed {{ background: var(--teal); border-color: var(--teal); }}
    .waffle-cell.installed {{ background: repeating-linear-gradient(-45deg, rgba(192,132,252,0.75), rgba(192,132,252,0.75) 3px, transparent 3px, transparent 6px); border-color: var(--lavender); }}
    .waffle-cell.dropped {{ background: rgba(250,245,255,0.06); }}
    .waffle-cell.dim {{ opacity: 0.2; }}
    .waffle-kpi-big {{ font-size: clamp(3.1rem, 5vw, 4.4rem); font-weight: 800; line-height: 0.95; color: var(--teal); }}
    .waffle-kpi-desc {{ font-size: 0.9rem; color: var(--ink-muted); margin-top: 10px; }}
    #folio-tooltip {{ position: fixed; pointer-events: none; z-index: 9999; opacity: 0; transition: opacity 0.14s ease; background: #231130; border: 1px solid var(--ink); box-shadow: 0 14px 32px rgba(15,6,24,0.55); padding: 12px 14px; max-width: 310px; }}
    #folio-tooltip.visible {{ opacity: 1; }}
    .tt-head {{ display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }}
    .tt-img {{ width: 48px; height: 48px; object-fit: cover; border-radius: 4px; border: 1px solid var(--border-strong); filter: saturate(0.85) contrast(1.06) brightness(0.94); }}
    .tt-kicker {{ font-family: var(--font-mono); font-size: 0.68rem; text-transform: uppercase; color: var(--ink-muted); }}
    .tt-big {{ font-size: 1.2rem; font-weight: 800; }}
    .tt-body {{ font-size: 0.8rem; color: var(--ink-muted); margin-top: 4px; }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-brand">{cfg["brand_prefix"]} <span>{cfg["brand_subtitle"]}</span></div>
    <div class="topbar-meta">{cfg["topbar_meta"]}</div>
  </header>

  <main class="container">
    <section class="spread">
      <div class="hero-linear">
        <div class="sec-kicker">{cfg["hero"]["kicker"]}</div>
        <h1 class="hero-title">{cfg["hero"]["title"]}</h1>
        <div class="hairline"></div>
        {hero_ps}
      </div>
      <div class="kpi-strip">{kpi_cells}</div>
    </section>

    <section class="spread">
      <div class="sec-kicker">02 — Comparación principal</div>
      <h2 class="sec-title">Comparación visual de tamaños del efecto reportados (estudios independientes)</h2>
      <div class="hairline"></div>
      <div class="chart-panel">
        <div class="stimulus-grid" id="stimulus-grid"></div>
      </div>
    </section>
  </main>

  <div id="folio-tooltip" role="tooltip" aria-hidden="true">
    <div class="tt-head">
      <img id="tt-img" class="tt-img" src="" alt="" style="display:none;" />
      <div><div class="tt-kicker" id="tt-kicker"></div><div class="tt-big" id="tt-big"></div></div>
    </div>
    <div class="tt-body" id="tt-body"></div>
  </div>

  <script>
    const FOREST_DATA = {json.dumps(cfg["forest_data"], ensure_ascii=False)};
    const ABCD_DATA = {json.dumps(cfg["abcd_data"], ensure_ascii=False)};
    const COLOR_MAP = {{ "Mejora": "{t["teal"]}", "Control/Neutro": "{t["lavender"]}", "Deterioro": "{t["coral"]}" }};
    const ALL = [
      ...FOREST_DATA.map(r => ({{ ...r, metricText: `Efecto: ${{r.d >= 0 ? '+' : ''}}${{r.d.toFixed(2)}}` }})),
      ...ABCD_DATA.map(r => ({{ ...r, metricText: `A 2 años: ${{r.beta >= 0 ? '+' : ''}}${{r.beta.toFixed(2)}}` }}))
    ];
    const tooltip = document.getElementById("folio-tooltip");
    function showTT(e, d) {{
      const img = document.getElementById("tt-img");
      img.src = d.img; img.style.display = "block";
      document.getElementById("tt-kicker").textContent = `${{d.estudio}} · ${{d.dominio}}`;
      document.getElementById("tt-big").textContent = d.metricText;
      document.getElementById("tt-big").style.color = COLOR_MAP[d.tipo];
      document.getElementById("tt-body").textContent = d.note;
      tooltip.classList.add("visible");
      tooltip.style.left = (e.clientX + 16) + "px";
      tooltip.style.top = (e.clientY + 16) + "px";
    }}
    const grid = document.getElementById("stimulus-grid");
    ALL.forEach(item => {{
      const col = COLOR_MAP[item.tipo];
      const card = document.createElement("div");
      card.className = "stim-card";
      card.innerHTML = `<div class="photo-frame" style="width:68px;height:68px;border-color:${{col}}"><img src="${{item.img}}" onerror="this.src='${{item.fallback}}'" alt="${{item.label}}" /></div><div><div class="stim-title">${{item.label}}</div><div class="stim-plain">${{item.plain}}</div><div class="stim-metric" style="color:${{col}}">${{item.metricText}}</div></div>`;
      card.addEventListener("mouseenter", e => showTT(e, item));
      card.addEventListener("mousemove", e => {{ tooltip.style.left = (e.clientX + 16) + "px"; tooltip.style.top = (e.clientY + 16) + "px"; }});
      card.addEventListener("mouseleave", () => tooltip.classList.remove("visible"));
      grid.appendChild(card);
    }});
  </script>
</body>
</html>"""


if __name__ == "__main__":
    out = Path(CONFIG["output_file"])
    out.write_text(build_html(CONFIG), encoding="utf-8")
    print(f"Tablero generado correctamente en: {out.resolve()}")
