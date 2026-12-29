# Tablero Cognitivo: Pantallas, Videojuegos y Atención Sostenida

Visualización ejecutiva interactiva en vivo: **[https://madeleynacosta.github.io/tablero-cognitivo-pantallas/](https://madeleynacosta.github.io/tablero-cognitivo-pantallas/)**

Este proyecto analiza y cruza de forma rigurosa 4 estudios científicos sobre el impacto cognitivo de las pantallas, el scroll corto, la desconexión móvil y los videojuegos activos (*Castelo et al. 2025*, *Becker et al. 2024*, *Chiossi et al. 2023* y *Sauce et al. 2022*).

---

## Arquitectura del Proyecto (2 Niveles + Validación)

```mermaid
flowchart LR
    A["Fuentes Originales<br/>OSF · PMC · GitHub · ABCD"] --> B["Limpieza y Estandarización<br/>estandarizar_estudios.py"]
    B --> C["Modelo Estrella Normalizado<br/>estudios_cruce.csv (13 x 16)"]
    C --> D["Validación y Tests Unitarios<br/>tests/test_validacion_datos.py"]
    C --> E["Modelo Discriminativo<br/>modelo_discriminativo.py"]
    C --> F["Visualización Ejecutiva<br/>index.html (GitHub Pages)"]
```

---

## Checklist de Rigor Analítico y Uso Responsable de IA

1. **Verificación factual contra papers originales (sin confiar a ciegas):**
   - Se corrigió la afirmación del video (*«2 años perdidos en TikTok»*) contra el artículo original de *Castelo et al. (2025, PNAS Nexus)*: bloquear internet móvil 2 semanas revierte aproximadamente **10 años de declive cognitivo asociado a la edad** en atención sostenida (`gradCPT dz = +0.23`).
2. **Cuestionamiento del cruce (qué SÍ tiene sentido comparar):**
   - Se descartó el `JOIN` fila por fila entre poblaciones distintas y se redujo el tablero a los **3 gráficos esenciales** centrados en el eje comparable (**Atención y Foco**), separando la cohorte observacional infantil (*Sauce et al., 2022*, $N = 9,855$) como bloque de contexto aparte.
3. **Limpieza y cálculo reproducible con Python:**
   - [`estandarizar_estudios.py`](estandarizar_estudios.py) descarga y limpia los microdatos abiertos de *Chiossi et al.* (`data/acc.csv`) y *Becker et al.* (`SCZ_Becker_Fischer_etal_2022_dataA.Rdata`), aplicando el filtro oficial de outliers (`±3 SD`) y calculando tamaños del efecto estandarizados ($d$ y diferencia de diferencias).
4. **Tests unitarios automatizados:**
   - [`tests/test_validacion_datos.py`](tests/test_validacion_datos.py) valida integridad del esquema, consistencia matemática (`ci_95_low < effect_size_d < ci_95_high`), muestras positivas, hallazgos clave y calibración del modelo.
   - Ejecución local: `python3 -m unittest discover -s tests -v`
5. **Modelo discriminativo / de decisión probabilístico:**
   - [`modelo_discriminativo.py`](modelo_discriminativo.py) estima probabilidades calibradas (*Beta-Binomial con prior Laplace*) y audita anomalías estadísticas:

| Tipo de estímulo | P(Mejora significativa) | P(Deterioro) | Efecto ponderado ($d$) | Veredicto |
| :--- | :---: | :---: | :---: | :--- |
| **Desconexión móvil** | **83.3%** | 16.7% | `+0.380` | Beneficio probable |
| **Videojuego activo** | **83.3%** | 16.7% | `+0.245` | Beneficio probable |
| **Control / Neutro** | 25.0% | 50.0% | `+0.166` | Efecto neutro / incierto |
| **Scroll corto / Redes** | 25.0% | **75.0%** | `-0.423` | Riesgo / Deterioro probable |

> **Alerta automática del auditor:** *TikTok 10 min* presenta un tamaño de efecto extremo (`d = -1.622`) con muestra pequeña (`n = 15` por rama), por lo que requiere cautela y replicación a mayor escala.
