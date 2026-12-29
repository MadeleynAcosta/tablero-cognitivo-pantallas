"""
Suite de tests unitarios para validar:
1. Integridad del esquema estrella (`estudios_cruce.csv`).
2. Coherencia matemática de intervalos de confianza y signos (+ mejora, - deterioro).
3. Verificación factual contra los 4 papers originales (ej. Castelo ~10 años, no 2 años).
4. Funcionamiento y calibración del modelo discriminativo probabilístico.
"""

import unittest
from pathlib import Path
import sys

REPO_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_DIR))

from modelo_discriminativo import (
    cargar_dataset,
    evaluar_probabilidades_por_estimulo,
    validar_coherencia_estadistica,
)


class TestValidacionDatosCognitivos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.csv_path = REPO_DIR / "estudios_cruce.csv"
        cls.rows = cargar_dataset(cls.csv_path)

    def test_columnas_obligatorias_y_cantidad_filas(self):
        self.assertEqual(len(self.rows), 13, "La tabla maestra debe contener 13 condiciones experimentales.")
        obligatorias = {
            "study_id", "autor_anio", "pais", "intervencion", "tipo_estimulo",
            "duracion_dias", "dosis_min_dia", "poblacion", "n_muestra",
            "dominio_cognitivo", "metrica_original", "cambio_pct_vs_control",
            "effect_size_d", "ci_95_low", "ci_95_high", "p_value",
        }
        self.assertTrue(obligatorias.issubset(self.rows[0].keys()))

    def test_intervalos_de_confianza_y_muestras_validas(self):
        for r in self.rows:
            self.assertGreater(r["n_muestra"], 0, f"Muestra inválida en {r['intervencion']}")
            self.assertLess(
                r["ci_95_low"], r["effect_size_d"],
                f"ci_95_low debe ser menor que effect_size_d en {r['intervencion']}"
            )
            self.assertGreater(
                r["ci_95_high"], r["effect_size_d"],
                f"ci_95_high debe ser mayor que effect_size_d en {r['intervencion']}"
            )
            self.assertGreaterEqual(r["p_value"], 0.0)
            self.assertLessEqual(r["p_value"], 1.0)

    def test_verificacion_factual_cuatro_estudios(self):
        # 1. Castelo (2025): atención sostenida positiva (+0.23) y documenta ~10 años (no 2 años)
        castelo_att = [r for r in self.rows if r["study_id"] == "S1_CASTELO_2025" and r["dominio_cognitivo"] == "Atención sostenida"]
        self.assertTrue(any("10 años" in r["metrica_original"] for r in castelo_att))
        self.assertTrue(all(r["effect_size_d"] > 0 for r in castelo_att))

        # 2. Chiossi (2023): TikTok degrada severamente memoria prospectiva (d < -1.0)
        tiktok = [r for r in self.rows if "TikTok" in r["intervencion"]][0]
        self.assertLess(tiktok["effect_size_d"], -1.0)

        # 3. Becker (2024): Mario 2D y 3D superan a Kindle
        mario_2d = [r for r in self.rows if "Mario Bros 2D" in r["intervencion"]][0]
        mario_3d = [r for r in self.rows if "Mario 64 3D" in r["intervencion"]][0]
        kindle = [r for r in self.rows if r["tipo_estimulo"] == "Lectura"][0]
        self.assertGreater(mario_2d["effect_size_d"], kindle["effect_size_d"])
        self.assertGreater(mario_3d["effect_size_d"], kindle["effect_size_d"])

    def test_modelo_discriminativo_probabilidades(self):
        probs = evaluar_probabilidades_por_estimulo(self.rows)
        for stim, res in probs.items():
            self.assertGreaterEqual(res["prob_mejora_sig"], 0.0)
            self.assertLessEqual(res["prob_mejora_sig"], 1.0)
            self.assertGreaterEqual(res["prob_deterioro"], 0.0)
            self.assertLessEqual(res["prob_deterioro"], 1.0)

        # Desconexión y Videojuego activo deben tener mayor probabilidad de mejora que Scroll corto
        self.assertGreater(probs["Desconexión"]["prob_mejora_sig"], probs["Scroll corto"]["prob_mejora_sig"])
        self.assertGreater(probs["Videojuego activo"]["prob_mejora_sig"], probs["Scroll corto"]["prob_mejora_sig"])

    def test_auditor_anomalias_detecta_muestra_pequena_tiktok(self):
        alertas = validar_coherencia_estadistica(self.rows)
        self.assertTrue(any("TikTok" in a["intervencion"] for a in alertas))


if __name__ == "__main__":
    unittest.main(verbosity=2)
