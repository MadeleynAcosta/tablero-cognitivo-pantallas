import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Datos tomados del tablero analizado en la conversación (con correcciones de rigor)
forest_data = pd.DataFrame([
    {"label": "Super Mario 2D (8 sem)", "estudio": "Becker 2024", "dominio": "Atención CPT", "d": 0.36, "low": 0.07, "high": 0.66, "n": 40, "tipo": "Mejora"},
    {"label": "Super Mario 3D (8 sem)", "estudio": "Becker 2024", "dominio": "Atención CPT", "d": 0.25, "low": 0.01, "high": 0.50, "n": 43, "tipo": "Mejora"},
    {"label": "Bloqueo internet móvil (2 sem)", "estudio": "Castelo 2025", "dominio": "Atención sostenida", "d": 0.23, "low": 0.12, "high": 0.34, "n": 313, "tipo": "Mejora"},
    {"label": "YouTube 10 min (video largo)", "estudio": "Chiossi 2023", "dominio": "Memoria prospectiva", "d": 0.00, "low": -0.51, "high": 0.51, "n": 15, "tipo": "Control/Neutro"},
    {"label": "Lectura Kindle (control activo)", "estudio": "Becker 2024", "dominio": "Atención CPT", "d": -0.11, "low": -0.41, "high": 0.19, "n": 44, "tipo": "Control/Neutro"},
    {"label": "TikTok 10 min (scroll corto)", "estudio": "Chiossi 2023", "dominio": "Memoria prospectiva", "d": -1.62, "low": -2.35, "high": -0.89, "n": 15, "tipo": "Deterioro"},
])

# Guardar CSV maestro limpio para portafolio
forest_data.to_csv("estudios_cruce_limpio.csv", index=False)

# Paleta editorial conservando el fondo morado ciruela + alto contraste semántico
BG_MAIN = "#4B2862"
CARD_BG = "#532D6D"
BORDER = "#7E57A0"
INK = "#FAF5FF"
MUTED = "#D8B4FE"

COLOR_POS = "#2DD4BF"      # Turquesa luminoso (mejora)
COLOR_NEG = "#FB923C"      # Coral/naranja cálido (deterioro)
COLOR_CTRL = "#C084FC"     # Lavanda/violeta (control / neutro)
GRID_CLR = "#6E428E"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(15, 11.5), dpi=180, facecolor=BG_MAIN)
gs = fig.add_gridspec(3, 2, height_ratios=[1.25, 1.0, 0.72], hspace=0.45, wspace=0.22,
                      left=0.06, right=0.95, top=0.88, bottom=0.09)

# Encabezado
fig.text(0.06, 0.945, "¿Importa el tiempo de pantalla o el tipo de estímulo?",
         fontsize=20, fontweight="bold", color=INK)
fig.text(0.06, 0.916, "Comparación visual de tamaños del efecto reportados (estudios independientes) (Cohen's d e IC 95%), adherencia al bloqueo y trayectoria Pre/Post — con aclaración de dominios y significancia",
         fontsize=10.5, color=MUTED)

# --- GRÁFICO 1: FOREST PLOT (arriba, ancho completo) ---
ax1 = fig.add_subplot(gs[0, :])
ax1.set_facecolor(CARD_BG)
for spine in ["top", "right"]:
    ax1.spines[spine].set_visible(False)
for spine in ["left", "bottom"]:
    ax1.spines[spine].set_color(BORDER)

y_pos = np.arange(len(forest_data))[::-1]
color_map = {"Mejora": COLOR_POS, "Control/Neutro": COLOR_CTRL, "Deterioro": COLOR_NEG}

ax1.axvline(0, color=INK, linewidth=1.3, linestyle="-", zorder=2)
ax1.axvspan(-2.6, 0, color="#3B1E4F", alpha=0.55, zorder=0)
ax1.axvspan(0, 1.1, color="#5F367B", alpha=0.35, zorder=0)
ax1.grid(axis="x", color=GRID_CLR, linestyle="--", linewidth=0.8, zorder=1)

for idx, row in forest_data.iterrows():
    y = y_pos[idx]
    c = color_map[row["tipo"]]
    ax1.plot([row["low"], row["high"]], [y, y], color=c, linewidth=2.5, zorder=3)
    ax1.scatter(row["d"], y, color=c, s=100, edgecolors="#3B1E4F", linewidth=1.5, zorder=4)
    txt = f"{row['d']:+.2f} [{row['low']:.2f}, {row['high']:.2f}]  (n={row['n']})"
    ax1.text(1.13, y, txt, va="center", ha="left", fontsize=9.5, family="monospace",
             color=c if row["tipo"] != "Control/Neutro" else INK, fontweight="bold")

ax1.set_yticks(y_pos)
ax1.set_yticklabels([f"{r['label']}  ·  {r['estudio']} ({r['dominio']})" for _, r in forest_data.iterrows()],
                    fontsize=9.8, color=INK)
ax1.set_xlim(-2.6, 1.1)
ax1.set_xticks([-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0])
ax1.tick_params(axis="x", colors=MUTED)
ax1.set_xlabel("Tamaño del efecto estandarizado (Cohen's d, IC 95%)  ·  ← Deterioro   |   Mejora →",
               fontsize=10, color=MUTED, labelpad=8)
ax1.set_title("1. Cruce principal por tipo de estímulo (nota: TikTok mide memoria prospectiva; el resto mide atención)",
              loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=12)

legend_handles = [
    patches.Patch(color=COLOR_POS, label="Mejora (+)"),
    patches.Patch(color=COLOR_CTRL, label="Control / Neutro"),
    patches.Patch(color=COLOR_NEG, label="Deterioro (−)"),
]
leg = ax1.legend(handles=legend_handles, loc="upper right", frameon=True, facecolor="#3B1E4F",
                 edgecolor=BORDER, fontsize=9.5, ncol=3)
for text in leg.get_texts():
    text.set_color(INK)

# --- GRÁFICO 2: EMBUDO DE ADHERENCIA (abajo izquierda) ---
ax2 = fig.add_subplot(gs[1, 0])
ax2.set_facecolor(CARD_BG)
for spine in ["top", "right"]:
    ax2.spines[spine].set_visible(False)
for spine in ["left", "bottom"]:
    ax2.spines[spine].set_color(BORDER)

steps = ["Inscritos al reto", "Instalaron bloqueo", "≥10 días de 14"]
counts = [467, 266, 119]
pcts = [c / counts[0] * 100 for c in counts]
y2 = np.arange(len(steps))[::-1]

ax2.barh(y2, pcts, height=0.52, color=[COLOR_CTRL, "#A855F7", COLOR_POS], edgecolor="none")
for y, c, p in zip(y2, counts, pcts):
    ax2.text(p + 2.2, y, f"{c} ({p:.1f}%)", va="center", ha="left", fontsize=10, fontweight="bold", color=INK)

ax2.set_yticks(y2)
ax2.set_yticklabels(steps, fontsize=10, color=INK)
ax2.set_xlim(0, 130)
ax2.tick_params(axis="x", colors=MUTED)
ax2.set_xlabel("% respecto a inscritos (n analítico total = 313)", fontsize=9.5, color=MUTED)
ax2.set_title("2. Fricción real del bloqueo móvil (Castelo et al., 2025)",
              loc="left", fontsize=12, fontweight="bold", color=INK, pad=10)
ax2.grid(axis="x", color=GRID_CLR, linestyle="--", linewidth=0.8)

# --- GRÁFICO 3: DUMBBELL PRE VS POST (abajo derecha) ---
ax3 = fig.add_subplot(gs[1, 1])
ax3.set_facecolor(CARD_BG)
for spine in ["top", "right"]:
    ax3.spines[spine].set_visible(False)
for spine in ["left", "bottom"]:
    ax3.spines[spine].set_color(BORDER)

dumbbell_rows = [
    ("Sanos · Mario 2D", 47.4, 52.5, "+5.1", COLOR_POS),
    ("Sanos · Mario 3D", 50.8, 51.9, "+1.1", COLOR_POS),
    ("Sanos · Kindle (Ctrl)", 49.8, 48.8, "-1.0", COLOR_CTRL),
    ("Clínicos · Mario 3D", 41.7, 44.0, "+2.3", COLOR_POS),
    ("Clínicos · Mario 2D", 44.1, 44.0, "-0.1", COLOR_CTRL),
    ("Clínicos · Kindle (Ctrl)", 38.7, 37.2, "-1.5", COLOR_NEG),
]
y3 = np.arange(len(dumbbell_rows))[::-1]
ax3.axvline(45, color=GRID_CLR, linestyle=":", linewidth=1.2)

for idx, (lbl, pre, post, delta, col) in enumerate(dumbbell_rows):
    y = y3[idx]
    ax3.plot([pre, post], [y, y], color=col, linewidth=2.6, zorder=2)
    ax3.scatter(pre, y, color=CARD_BG, edgecolors=col, linewidth=2.2, s=75, zorder=3,
                label="Pre (Sem 0)" if idx == 0 else "")
    ax3.scatter(post, y, color=col, edgecolors="#3B1E4F", linewidth=1.2, s=85, zorder=4,
                label="Post (Sem 8)" if idx == 0 else "")
    ax3.text(55.6, y, f"Δ {delta}", va="center", ha="left", fontsize=9.5, family="monospace",
             fontweight="bold", color=col)

ax3.set_yticks(y3)
ax3.set_yticklabels([r[0] for r in dumbbell_rows], fontsize=9.5, color=INK)
ax3.set_xlim(35, 59.8)
ax3.tick_params(axis="x", colors=MUTED)
ax3.set_xlabel("Puntaje MCCB CPT (mayor = mejor atención)", fontsize=9.5, color=MUTED)
ax3.set_title("3. Videojuegos vs. Lectura · 8 semanas (Becker et al., 2024)",
              loc="left", fontsize=12, fontweight="bold", color=INK, pad=10)
ax3.grid(axis="x", color=GRID_CLR, linestyle="--", linewidth=0.8)

# --- BLOQUE 4: CONTEXTO LONGITUDINAL (abajo completo) ---
ax4 = fig.add_subplot(gs[2, :])
ax4.set_facecolor(CARD_BG)
for spine in ["top", "right"]:
    ax4.spines[spine].set_visible(False)
for spine in ["left", "bottom"]:
    ax4.spines[spine].set_color(BORDER)

abcd_labels = ["Redes sociales (n.s.)", "Videos / TV (n.s.*)", "Videojuegos"]
abcd_betas = [-0.07, 0.12, 0.17]
y4 = np.arange(len(abcd_labels))

bars = ax4.barh(y4, abcd_betas, height=0.52, color=[COLOR_CTRL, "#94A3B8", COLOR_POS])
bars[0].set_alpha(0.55)
bars[1].set_hatch("//")
bars[1].set_edgecolor("#FAF5FF")
bars[1].set_alpha(0.55)

ax4.axvline(0, color=INK, linewidth=1.2)
for y, b in zip(y4, abcd_betas):
    ha = "left" if b >= 0 else "right"
    offset = 0.012 if b >= 0 else -0.012
    ax4.text(b + offset, y, f"β = {b:+.2f}", va="center", ha=ha, fontsize=9.5,
             fontweight="bold", color=INK)

ax4.set_yticks(y4)
ax4.set_yticklabels(abcd_labels, fontsize=9.8, color=INK)
ax4.set_xlim(-0.22, 0.34)
ax4.tick_params(axis="x", colors=MUTED)
ax4.set_xlabel("Efecto estandarizado (β) a 2 años en inteligencia (Cohorte ABCD, N = 9,855 · Sauce et al., 2022)",
               fontsize=9.5, color=MUTED)
ax4.set_title("4. Contexto observacional longitudinal (no sustituye el cruce experimental)",
              loc="left", fontsize=11.5, fontweight="bold", color=INK, pad=8)
ax4.grid(axis="x", color=GRID_CLR, linestyle="--", linewidth=0.8)

fig.text(0.06, 0.02,
         "Nota metodológica: No es un meta-análisis conjunto; cada estudio usa distinta población, escala e intervalo. *Videos/TV deja de ser significativo al ajustar por educación parental.",
         fontsize=8.8, color=MUTED)

output_name = "tablero_cruce_estudios_corregido.png"
plt.savefig(output_name, dpi=180, facecolor=BG_MAIN)
print("Guardado:", output_name)
