# Principales ciberataques en España en 2026 (Google Colab)
# Fuente: Channel Partner, "Principales ciberataques en España en 2026"
#         (actualizado el 30 nov 2026) -> PDF en este directorio
import pandas as pd
import matplotlib.pyplot as plt

ataques = pd.DataFrame([
    (1,  "Endesa",                "Filtración de datos"),
    (2,  "Ministerio de Hacienda", "Filtración de datos"),
    (3,  "Puerto de Vigo",        "Ransomware"),
    (4,  "Basic Fit",             "Filtración de datos"),
    (4,  "Inditex (proveedor)",   "Filtración de datos"),
    (5,  "Ahorramás",             "Ransomware"),
    (7,  "Universidad de Alicante", "Malware"),
    (9,  "Adif y Renfe",          "Filtración de datos"),
    (11, "Ayto. de La Laguna",    "Sin determinar"),
    (11, "K-tuin",                "Filtración de datos"),
    (11, "Sanitas",               "Filtración de datos"),
], columns=["mes", "entidad", "tipo"])

# --- Tabla: tipos de incidente ---
tabla = ataques.groupby("tipo")["entidad"].agg(Incidentes="count", Entidades=", ".join)
display(tabla.sort_values("Incidentes", ascending=False))

# --- Gráfico: incidentes por mes (los meses sin ataques cuentan como 0) ---
meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov"]
por_mes = ataques["mes"].value_counts().reindex(range(1, 12), fill_value=0)

fig, ax = plt.subplots(figsize=(10, 4))
barras = ax.bar(meses, por_mes.values, color="#257de0", width=0.6)
ax.bar_label(barras, padding=3)
ax.set_yticks(range(0, por_mes.max() + 2))
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Principales ciberataques en España por mes (ene–nov 2026)",
             loc="left", weight="bold")
fig.text(0.01, -0.03, "Fuente: Channel Partner (30 nov 2026). Selección de casos "
         "destacados en prensa, no el total de incidentes.", fontsize=8, color="#666")
plt.show()
