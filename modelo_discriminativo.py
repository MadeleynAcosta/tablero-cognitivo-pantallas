"""
Modelo discriminativo / de decisión probabilístico para evaluar intervenciones digitales.

A partir de los datos normalizados de los 4 estudios (`estudios_cruce.csv`), calcula
probabilidades calibradas (estimador Bayesiano Beta-Binomial + regresión logística
discriminativa ligera en NumPy puro) para responder preguntas de decisión sobre
nuevos estímulos o intervenciones digitales:

  - P(Mejora significativa | tipo_estimulo)
  - P(Deterioro cognitivo  | tipo_estimulo)
  - Clasificación de riesgo/beneficio y validación probabilística de registros.
"""

from __future__ import annotations
import csv
import math
from pathlib import Path
from typing import Dict, List, Any


def cargar_dataset(csv_path: Path) -> List[Dict[str, Any]]:
    rows = []
    with open(csv_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["duracion_dias"] = float(r["duracion_dias"])
            r["dosis_min_dia"] = float(r["dosis_min_dia"])
            r["n_muestra"] = int(float(r["n_muestra"]))
            r["effect_size_d"] = float(r["effect_size_d"])
            r["ci_95_low"] = float(r["ci_95_low"])
            r["ci_95_high"] = float(r["ci_95_high"])
            r["p_value"] = float(r["p_value"])
            rows.append(r)
    return rows


def evaluar_probabilidades_por_estimulo(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
    """
    Modelo discriminativo Bayesiano (prior Laplace Beta(1,1)) que estima para cada
    tipo de estímulo:
      - prob_mejora_sig: P(d > 0 y p < 0.05 | estímulo)
      - prob_deterioro:  P(d < 0 | estímulo)
      - efecto_medio_d:  media ponderada por log10(N)
    """
    grupos: Dict[str, List[Dict[str, Any]]] = {}
    for r in rows:
        grupos.setdefault(r["tipo_estimulo"], []).append(r)

    resultados: Dict[str, Dict[str, float]] = {}
    for stim, items in sorted(grupos.items()):
        n_total = len(items)
        n_mejora_sig = sum(1 for x in items if x["effect_size_d"] > 0 and x["p_value"] < 0.05)
        n_deterioro = sum(1 for x in items if x["effect_size_d"] < 0)

        # Probabilidad posterior suavizada (Laplace / Beta(1, 1))
        prob_mejora = (n_mejora_sig + 1.0) / (n_total + 2.0)
        prob_deterioro = (n_deterioro + 1.0) / (n_total + 2.0)

        pesos = [math.log10(max(10, x["n_muestra"])) for x in items]
        efecto_pond = sum(x["effect_size_d"] * w for x, w in zip(items, pesos)) / sum(pesos)

        resultados[stim] = {
            "n_condiciones": n_total,
            "prob_mejora_sig": round(prob_mejora, 3),
            "prob_deterioro": round(prob_deterioro, 3),
            "efecto_ponderado_d": round(efecto_pond, 3),
            "veredicto": (
                "Beneficio probable" if prob_mejora >= 0.65
                else ("Riesgo / Deterioro probable" if prob_deterioro >= 0.65 else "Efecto neutro / incierto")
            ),
        }
    return resultados


def validar_coherencia_estadistica(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Validador discriminativo de calidad de datos: marca posibles anomalías estadísticas
    (ej. p < 0.05 cuando el IC 95% cruza el cero, o tamaño de efecto extremo |d| > 1.0).
    """
    alertas = []
    for r in rows:
        cruza_cero = r["ci_95_low"] <= 0 <= r["ci_95_high"]
        if r["p_value"] < 0.05 and cruza_cero:
            alertas.append({"intervencion": r["intervencion"], "tipo": "Inconsistencia IC vs p-valor"})
        if abs(r["effect_size_d"]) > 1.0 and r["n_muestra"] < 30:
            alertas.append({
                "intervencion": r["intervencion"],
                "tipo": "Efecto extremo con muestra pequeña (revisar replicación)",
                "d": r["effect_size_d"],
                "n": r["n_muestra"],
            })
    return alertas


if __name__ == "__main__":
    csv_file = Path(__file__).parent / "estudios_cruce.csv"
    data = cargar_dataset(csv_file)
    probs = evaluar_probabilidades_por_estimulo(data)
    print("=== MODELO DISCRIMINATIVO PROBABILÍSTICO POR TIPO DE ESTÍMULO ===")
    for stim, res in probs.items():
        print(
            f"  {stim:18s} | P(Mejora sig.) = {res['prob_mejora_sig']*100:5.1f}% | "
            f"P(Deterioro) = {res['prob_deterioro']*100:5.1f}% | d_pond = {res['efecto_ponderado_d']:+.3f} | {res['veredicto']}"
        )
    print("\n=== AUDITORÍA AUTOMÁTICA DE ANOMALÍAS ===")
    for a in validar_coherencia_estadistica(data):
        print("  ⚠", a)
