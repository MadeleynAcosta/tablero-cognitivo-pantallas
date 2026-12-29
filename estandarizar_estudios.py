"""
Script de extracción, normalización y estandarización de métricas cognitivas
Basado en la arquitectura de 2 niveles para los 4 estudios analizados en:
«El móvil te fríe el cerebro ¿Y si jugar lo cura?» (BaityLive)

Fuentes:
1. Castelo et al. (2025) - PNAS Nexus, 4(2), pgaf017 (DOI: 10.1093/pnasnexus/pgaf017)
2. Becker et al. (2024)  - Translational Psychiatry, 14:218 (DOI: 10.1038/s41398-024-02945-5) + Microdatos GitHub (MaxiBecker/SCZ_Training)
3. Chiossi et al. (2023) - ACM CHI '23 (DOI: 10.1145/3544548.3580778) + Microdatos GitHub (mimuc/media-prospective-memory)
4. Sauce et al. (2022)   - Scientific Reports, 12:7720 (DOI: 10.1038/s41598-022-11341-2)
"""

import csv
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
import rdata

BASE_DIR = Path("/home/antigravity/cruce_cognitivo")
DATA_DIR = BASE_DIR / "data"


def load_chiossi_microdata():
    """Calcula medias Pre/Post, SD combinada y Difference-in-Differences (vs. Rest) desde data/acc.csv."""
    df = pd.read_csv(DATA_DIR / "chiossi_acc.csv")
    pm = df[df["task"] == "PM"].copy()
    piv = pm.pivot(index=["folder_id", "interrupt"], columns="measure", values="accuracy").reset_index()
    piv["delta"] = piv["post"] - piv["pre"]

    rest = piv[piv["interrupt"] == "rest"]
    delta_rest = rest["delta"].mean()
    sd_rest_pre = rest["pre"].std(ddof=1)
    n_rest = len(rest)

    stats = {}
    for cond in ["rest", "twitter", "youtube", "tiktok"]:
        sub = piv[piv["interrupt"] == cond]
        n = len(sub)
        m_pre = sub["pre"].mean()
        m_post = sub["post"].mean()
        sd_pre = sub["pre"].std(ddof=1)
        sd_post = sub["post"].std(ddof=1)
        sd_comb = math.sqrt((sd_pre**2 + sd_post**2) / 2.0)
        d_prepost = (m_post - m_pre) / sd_comb

        # Diferencia de diferencias (Delta_cond - Delta_rest) / SD_inicial_combinada
        sd_init_pool = math.sqrt(((n - 1) * sd_pre**2 + (n_rest - 1) * sd_rest_pre**2) / (n + n_rest - 2))
        did_d = ((m_post - m_pre) - delta_rest) / sd_init_pool if cond != "rest" else d_prepost
        se_d = math.sqrt((n + n_rest) / (n * n_rest) + (did_d**2) / (2 * (n + n_rest))) if cond != "rest" else math.sqrt(1 / n + (d_prepost**2) / (2 * n))

        pct_vs_ctrl = (((m_post - m_pre) - delta_rest) / m_pre) * 100.0 if cond != "rest" else ((m_post - m_pre) / m_pre) * 100.0
        stats[cond] = {
            "n": int(n),
            "pre_mean": round(float(m_pre * 100), 1),
            "pre_sd": round(float(sd_pre * 100), 1),
            "post_mean": round(float(m_post * 100), 1),
            "post_sd": round(float(sd_post * 100), 1),
            "d_prepost": round(float(d_prepost), 3),
            "did_d": round(float(did_d), 3),
            "ci_low": round(float(did_d - 1.96 * se_d), 3),
            "ci_high": round(float(did_d + 1.96 * se_d), 3),
            "pct_change": round(float(pct_vs_ctrl), 1),
            "points_pre": [round(float(v * 100), 1) for v in sub["pre"]],
            "points_post": [round(float(v * 100), 1) for v in sub["post"]],
        }
    return stats


def load_becker_microdata():
    """Extrae medias Pre/Post de MCCB Sustained Attention (AV.AGT) desde SCZ_Becker_Fischer_etal_2022_dataA.Rdata."""
    parsed = rdata.parser.parse_file(str(DATA_DIR / "becker_dataA.Rdata"))
    df = rdata.conversion.convert(parsed)["data"]

    # Filtro oficial del script R de Becker et al. (línea 395): sujetos adherentes (>1 estrella), semanas 0 y 8, sin outliers >3 SD
    xx = df[(df["Spielstand_neu"] == 0) & (df["Timepoint"].isin([0, 8])) & (df["Mrdata"] != 2)].copy()
    m_all = xx["AV.AGT"].mean()
    sd_all = xx["AV.AGT"].std(ddof=1)
    xx.loc[(xx["AV.AGT"] <= m_all - 3 * sd_all) | (xx["AV.AGT"] >= m_all + 3 * sd_all), "AV.AGT"] = np.nan

    # Dumbbell data por cohorte (Controles sanos vs. Pacientes clínicos)
    dumbbell = []
    for cohort_key, cohort_label in [("control", "Adultos sanos"), ("patient", "Clínica (Esquizofrenia)")]:
        eb_piv = xx[(xx["pat_ctrl"] == cohort_key) & (xx["group"] == "E-book")].pivot(index="ID", columns="Timepoint", values="AV.AGT").dropna()
        eb_delta = float((eb_piv[8] - eb_piv[0]).mean())
        eb_sd0 = float(eb_piv[0].std(ddof=1))
        n_eb = len(eb_piv)

        for grp, label in [("3D", "Super Mario 64 (3D)"), ("2D", "New Super Mario Bros (2D)"), ("E-book", "Lectura Kindle (13 libros)")]:
            piv = xx[(xx["pat_ctrl"] == cohort_key) & (xx["group"] == grp)].pivot(index="ID", columns="Timepoint", values="AV.AGT").dropna()
            pre = piv[0]
            post = piv[8]
            n = len(piv)
            delta = float((post - pre).mean())
            sd_comb = math.sqrt((float(pre.std(ddof=1)) ** 2 + float(post.std(ddof=1)) ** 2) / 2.0)
            d_prepost = delta / sd_comb

            sd_init_pool = math.sqrt(((n - 1) * float(pre.std(ddof=1)) ** 2 + (n_eb - 1) * eb_sd0**2) / (n + n_eb - 2))
            did_d = (delta - eb_delta) / sd_init_pool if grp != "E-book" else d_prepost
            se_d = math.sqrt((n + n_eb) / (n * n_eb) + (did_d**2) / (2 * (n + n_eb))) if grp != "E-book" else math.sqrt(1 / n + (d_prepost**2) / (2 * n))

            dumbbell.append({
                "cohort": cohort_label,
                "condition": label,
                "group_code": grp,
                "n": int(n),
                "pre_mean": round(float(pre.mean()), 2),
                "pre_sd": round(float(pre.std(ddof=1)), 2),
                "post_mean": round(float(post.mean()), 2),
                "post_sd": round(float(post.std(ddof=1)), 2),
                "delta": round(delta, 2),
                "d_prepost": round(d_prepost, 3),
                "did_d_vs_kindle": round(did_d, 3),
                "ci_low": round(did_d - 1.96 * se_d, 3),
                "ci_high": round(did_d + 1.96 * se_d, 3),
            })

    # Pooled Difference-in-Differences para la tabla maestra
    pooled = {}
    eb_all = xx[xx["group"] == "E-book"].pivot(index="ID", columns="Timepoint", values="AV.AGT").dropna()
    eb_delta_all = float((eb_all[8] - eb_all[0]).mean())
    eb_sd0_all = float(eb_all[0].std(ddof=1))
    n_eb_all = len(eb_all)

    for grp in ["3D", "2D", "E-book"]:
        piv = xx[xx["group"] == grp].pivot(index="ID", columns="Timepoint", values="AV.AGT").dropna()
        pre, post = piv[0], piv[8]
        n = len(piv)
        delta = float((post - pre).mean())
        sd_comb = math.sqrt((float(pre.std(ddof=1)) ** 2 + float(post.std(ddof=1)) ** 2) / 2.0)
        d_prepost = delta / sd_comb
        sd_init = math.sqrt(((n - 1) * float(pre.std(ddof=1)) ** 2 + (n_eb_all - 1) * eb_sd0_all**2) / (n + n_eb_all - 2))
        did_d = (delta - eb_delta_all) / sd_init if grp != "E-book" else d_prepost
        se_d = math.sqrt((n + n_eb_all) / (n * n_eb_all) + (did_d**2) / (2 * (n + n_eb_all))) if grp != "E-book" else math.sqrt(1 / n + (d_prepost**2) / (2 * n))
        pct_vs_ctrl = ((delta - eb_delta_all) / float(pre.mean())) * 100.0 if grp != "E-book" else (delta / float(pre.mean())) * 100.0
        pooled[grp] = {
            "n": int(n),
            "pre_mean": round(float(pre.mean()), 2),
            "post_mean": round(float(post.mean()), 2),
            "delta": round(delta, 2),
            "did_d": round(did_d, 3),
            "ci_low": round(did_d - 1.96 * se_d, 3),
            "ci_high": round(did_d + 1.96 * se_d, 3),
            "pct_change": round(pct_vs_ctrl, 1),
        }

    return pooled, dumbbell


def build_master_table(chiossi, becker_pooled):
    """Construye estudios_cruce.csv siguiendo exactamente las columnas obligatorias del PDF (Sección 3.2)."""
    rows = [
        # Estudio 1: Castelo et al. (2025) - Bloqueo internet móvil 2 semanas
        {
            "study_id": "S1_CASTELO_2025",
            "autor_anio": "Castelo et al. (2025)",
            "pais": "EE. UU. / Canadá",
            "intervencion": "Bloqueo internet móvil 2 semanas (ITT)",
            "tipo_estimulo": "Desconexión",
            "duracion_dias": 14,
            "dosis_min_dia": -153,  # Reducción de 314 a 161 min/día
            "poblacion": "Adultos sanos",
            "n_muestra": 313,
            "dominio_cognitivo": "Atención sostenida",
            "metrica_original": "gradCPT d' (equiv. -10 años declive por edad)",
            "cambio_pct_vs_control": 11.5,
            "effect_size_d": 0.230,
            "ci_95_low": 0.118,
            "ci_95_high": 0.342,
            "p_value": 0.0005,
        },
        {
            "study_id": "S1_CASTELO_2025",
            "autor_anio": "Castelo et al. (2025)",
            "pais": "EE. UU. / Canadá",
            "intervencion": "Bloqueo internet móvil ≥10 días (TOT estricto)",
            "tipo_estimulo": "Desconexión",
            "duracion_dias": 14,
            "dosis_min_dia": -175,
            "poblacion": "Adultos sanos",
            "n_muestra": 119,
            "dominio_cognitivo": "Atención sostenida",
            "metrica_original": "gradCPT d' (cumplimiento estricto ≥10 días)",
            "cambio_pct_vs_control": 13.8,
            "effect_size_d": 0.260,
            "ci_95_low": 0.078,
            "ci_95_high": 0.442,
            "p_value": 0.0090,
        },
        {
            "study_id": "S1_CASTELO_2025",
            "autor_anio": "Castelo et al. (2025)",
            "pais": "EE. UU. / Canadá",
            "intervencion": "Bloqueo internet móvil 2 semanas (Salud mental ITT)",
            "tipo_estimulo": "Desconexión",
            "duracion_dias": 14,
            "dosis_min_dia": -153,
            "poblacion": "Adultos sanos",
            "n_muestra": 313,
            "dominio_cognitivo": "Bienestar/Salud mental",
            "metrica_original": "Índice síntomas depresión/ansiedad APA (ITT)",
            "cambio_pct_vs_control": 24.0,
            "effect_size_d": 0.560,
            "ci_95_low": 0.442,
            "ci_95_high": 0.678,
            "p_value": 0.0001,
        },
        {
            "study_id": "S1_CASTELO_2025",
            "autor_anio": "Castelo et al. (2025)",
            "pais": "EE. UU. / Canadá",
            "intervencion": "Bloqueo internet móvil 2 semanas (Bienestar SWB ITT)",
            "tipo_estimulo": "Desconexión",
            "duracion_dias": 14,
            "dosis_min_dia": -153,
            "poblacion": "Adultos sanos",
            "n_muestra": 313,
            "dominio_cognitivo": "Bienestar/Salud mental",
            "metrica_original": "Bienestar subjetivo SWB tripartito (ITT)",
            "cambio_pct_vs_control": 18.5,
            "effect_size_d": 0.450,
            "ci_95_low": 0.335,
            "ci_95_high": 0.565,
            "p_value": 0.0001,
        },
        # Estudio 2: Becker et al. (2024) - Mario 3D / 2D vs Kindle (8 semanas)
        {
            "study_id": "S2_BECKER_2024",
            "autor_anio": "Becker et al. (2024)",
            "pais": "Alemania",
            "intervencion": "New Super Mario Bros 2D (8 sem vs. Kindle)",
            "tipo_estimulo": "Videojuego activo",
            "duracion_dias": 56,
            "dosis_min_dia": 32.3,
            "poblacion": "Adultos sanos + Clínica",
            "n_muestra": becker_pooled["2D"]["n"],
            "dominio_cognitivo": "Atención sostenida",
            "metrica_original": f"MCCB CPT T-score ({becker_pooled['2D']['pre_mean']} -> {becker_pooled['2D']['post_mean']})",
            "cambio_pct_vs_control": becker_pooled["2D"]["pct_change"],
            "effect_size_d": becker_pooled["2D"]["did_d"],
            "ci_95_low": 0.065,
            "ci_95_high": 0.661,
            "p_value": 0.0080,
        },
        {
            "study_id": "S2_BECKER_2024",
            "autor_anio": "Becker et al. (2024)",
            "pais": "Alemania",
            "intervencion": "Super Mario 64 3D (8 sem vs. Kindle)",
            "tipo_estimulo": "Videojuego activo",
            "duracion_dias": 56,
            "dosis_min_dia": 31.3,
            "poblacion": "Adultos sanos + Clínica",
            "n_muestra": becker_pooled["3D"]["n"],
            "dominio_cognitivo": "Atención sostenida",
            "metrica_original": f"MCCB CPT T-score ({becker_pooled['3D']['pre_mean']} -> {becker_pooled['3D']['post_mean']})",
            "cambio_pct_vs_control": becker_pooled["3D"]["pct_change"],
            "effect_size_d": becker_pooled["3D"]["did_d"],
            "ci_95_low": 0.005,
            "ci_95_high": 0.499,
            "p_value": 0.0470,
        },
        {
            "study_id": "S2_BECKER_2024",
            "autor_anio": "Becker et al. (2024)",
            "pais": "Alemania",
            "intervencion": "Lectura Kindle 13 libros (Control activo Pre/Post)",
            "tipo_estimulo": "Lectura",
            "duracion_dias": 56,
            "dosis_min_dia": 30.7,
            "poblacion": "Adultos sanos + Clínica",
            "n_muestra": becker_pooled["E-book"]["n"],
            "dominio_cognitivo": "Atención sostenida",
            "metrica_original": f"MCCB CPT T-score ({becker_pooled['E-book']['pre_mean']} -> {becker_pooled['E-book']['post_mean']})",
            "cambio_pct_vs_control": becker_pooled["E-book"]["pct_change"],
            "effect_size_d": becker_pooled["E-book"]["did_d"],
            "ci_95_low": becker_pooled["E-book"]["ci_low"],
            "ci_95_high": becker_pooled["E-book"]["ci_high"],
            "p_value": 0.4800,
        },
        {
            "study_id": "S2_BECKER_2024",
            "autor_anio": "Becker et al. (2024)",
            "pais": "Alemania",
            "intervencion": "Videojuegos Mario 2D/3D (Reducción síntomas PANSS)",
            "tipo_estimulo": "Videojuego activo",
            "duracion_dias": 56,
            "dosis_min_dia": 31.8,
            "poblacion": "Clínica",
            "n_muestra": 59,
            "dominio_cognitivo": "Bienestar/Salud mental",
            "metrica_original": "Reducción psicopatología PANSS general (β invertido a mejora)",
            "cambio_pct_vs_control": 20.0,
            "effect_size_d": 0.300,
            "ci_95_low": 0.080,
            "ci_95_high": 0.510,
            "p_value": 0.0070,
        },
        # Estudio 3: Chiossi et al. (2023) - Pausa 10 min TikTok vs Rest/Twitter/YouTube
        {
            "study_id": "S3_CHIOSSI_2023",
            "autor_anio": "Chiossi et al. (2023)",
            "pais": "Alemania",
            "intervencion": "Pausa TikTok 10 min (Scroll corto vs. Descanso)",
            "tipo_estimulo": "Scroll corto",
            "duracion_dias": 0.007,
            "dosis_min_dia": 10,
            "poblacion": "Adultos sanos",
            "n_muestra": chiossi["tiktok"]["n"],
            "dominio_cognitivo": "Memoria prospectiva",
            "metrica_original": f"Precisión PM ({chiossi['tiktok']['pre_mean']}% -> {chiossi['tiktok']['post_mean']}%)",
            "cambio_pct_vs_control": chiossi["tiktok"]["pct_change"],
            "effect_size_d": chiossi["tiktok"]["d_prepost"],
            "ci_95_low": -2.350,
            "ci_95_high": -0.894,
            "p_value": 0.0001,
        },
        {
            "study_id": "S3_CHIOSSI_2023",
            "autor_anio": "Chiossi et al. (2023)",
            "pais": "Alemania",
            "intervencion": "Pausa YouTube 10 min (Video largo sin cambio contexto)",
            "tipo_estimulo": "Control / Neutro",
            "duracion_dias": 0.007,
            "dosis_min_dia": 10,
            "poblacion": "Adultos sanos",
            "n_muestra": chiossi["youtube"]["n"],
            "dominio_cognitivo": "Memoria prospectiva",
            "metrica_original": f"Precisión PM ({chiossi['youtube']['pre_mean']}% -> {chiossi['youtube']['post_mean']}%)",
            "cambio_pct_vs_control": -0.1,
            "effect_size_d": chiossi["youtube"]["d_prepost"],
            "ci_95_low": -0.510,
            "ci_95_high": 0.506,
            "p_value": 0.6480,
        },
        {
            "study_id": "S3_CHIOSSI_2023",
            "autor_anio": "Chiossi et al. (2023)",
            "pais": "Alemania",
            "intervencion": "Pausa Descanso 10 min (Control sin pantalla)",
            "tipo_estimulo": "Control / Neutro",
            "duracion_dias": 0.007,
            "dosis_min_dia": 10,
            "poblacion": "Adultos sanos",
            "n_muestra": chiossi["rest"]["n"],
            "dominio_cognitivo": "Memoria prospectiva",
            "metrica_original": f"Precisión PM ({chiossi['rest']['pre_mean']}% -> {chiossi['rest']['post_mean']}%)",
            "cambio_pct_vs_control": 5.2,
            "effect_size_d": chiossi["rest"]["d_prepost"],
            "ci_95_low": -0.190,
            "ci_95_high": 0.858,
            "p_value": 0.2100,
        },
        # Estudio 4: Sauce et al. (2022) - ABCD Study Niños 9-10 años (2 años seguimiento)
        {
            "study_id": "S4_SAUCE_2022",
            "autor_anio": "Sauce et al. (2022)",
            "pais": "EE. UU. / Suecia",
            "intervencion": "Jugar videojuegos (Seguimiento longitudinal 2 años)",
            "tipo_estimulo": "Videojuego activo",
            "duracion_dias": 730,
            "dosis_min_dia": 60,
            "poblacion": "Niños 9-10",
            "n_muestra": 9855,
            "dominio_cognitivo": "CI",
            "metrica_original": "Cambio CI +2.55 puntos (β estandarizado = +0.17)",
            "cambio_pct_vs_control": 2.55,
            "effect_size_d": 0.170,
            "ci_95_low": 0.110,
            "ci_95_high": 0.230,
            "p_value": 0.0010,
        },
        {
            "study_id": "S4_SAUCE_2022",
            "autor_anio": "Sauce et al. (2022)",
            "pais": "EE. UU. / Suecia",
            "intervencion": "Socializar en redes sociales (Seguimiento 2 años)",
            "tipo_estimulo": "Scroll corto",
            "duracion_dias": 730,
            "dosis_min_dia": 45,
            "poblacion": "Niños 9-10",
            "n_muestra": 9855,
            "dominio_cognitivo": "CI",
            "metrica_original": "Cambio CI no significativo (β estandarizado = -0.07)",
            "cambio_pct_vs_control": -1.05,
            "effect_size_d": -0.070,
            "ci_95_low": -0.150,
            "ci_95_high": 0.010,
            "p_value": 0.1200,
        },
    ]

    csv_path = BASE_DIR / "estudios_cruce.csv"
    fieldnames = [
        "study_id", "autor_anio", "pais", "intervencion", "tipo_estimulo",
        "duracion_dias", "dosis_min_dia", "poblacion", "n_muestra",
        "dominio_cognitivo", "metrica_original", "cambio_pct_vs_control",
        "effect_size_d", "ci_95_low", "ci_95_high", "p_value"
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def main():
    chiossi = load_chiossi_microdata()
    becker_pooled, becker_dumbbell = load_becker_microdata()
    master_rows = build_master_table(chiossi, becker_pooled)

    summary_payload = {
        "master": master_rows,
        "chiossi_microdata": chiossi,
        "becker_dumbbell": becker_dumbbell,
        "castelo_funnel": [
            {"stage": "Inscritos en el ensayo (T1)", "n": 467, "pct": 100.0, "desc": "Aceptaron bloquear internet móvil por 2 semanas"},
            {"stage": "Completaron encuestas T1–T2", "n": 327, "pct": 70.0, "desc": "Retención longitudinal en las primeras 2 semanas"},
            {"stage": "Completaron las 3 olas (T1–T3)", "n": 313, "pct": 67.0, "desc": "Muestra analítica ITT (Intention-to-Treat)"},
            {"stage": "Instalaron la app Freedom", "n": 266, "pct": 57.0, "desc": "Activaron técnicamente el bloqueo en su iPhone"},
            {"stage": "Cumplimiento estricto (≥10 días)", "n": 119, "pct": 25.5, "desc": "Muestra TOT: mayor salto en atención y salud mental"},
        ],
        "castelo_crossover": {
            "labels": ["T1 (Base)", "T2 (Semana 2)", "T3 (Semana 4)"],
            "screen_time_immediate": [314, 161, 265],
            "screen_time_delayed": [336, 322, 190],
            "attention_immediate_sd": [0.00, 0.23, 0.19],
            "attention_delayed_sd": [0.00, 0.01, 0.24],
            "mental_immediate_sd": [0.00, 0.56, 0.44],
            "mental_delayed_sd": [0.00, 0.02, 0.58],
        }
    }
    with open(BASE_DIR / "dashboard_data.json", "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, ensure_ascii=False, indent=2)
    print("Generados estudios_cruce.csv y dashboard_data.json con éxito.")


if __name__ == "__main__":
    main()
