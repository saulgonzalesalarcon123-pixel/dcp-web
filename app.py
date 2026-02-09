from flask import Flask, render_template, request
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

app = Flask(__name__)

@app.route('/', methods=['GET','POST'])
def index():

    if request.method == 'POST':
        file = request.files['archivo']

        # Leer Excel subido
        datos = pd.read_excel(file)

        golpes = datos.iloc[:,0].values
        prof_cm = datos.iloc[:,1].values

        # Convertir a mm
        prof_mm = prof_cm * 10

        # Cálculos DCP
        dcpi = np.diff(prof_mm)
        cbr = 292 / (dcpi ** 1.12)

        cbr_prom = np.mean(cbr)
        cbr_std = np.std(cbr, ddof=1)

        # --------------------------
        # Crear tabla de resultados
        # --------------------------
        tabla = []
        for i in range(len(cbr)):
            tabla.append([
                int(golpes[i+1]),
                round(dcpi[i],2),
                round(cbr[i],2)
            ])

        # --------------------------
        # Crear gráfico
        # --------------------------
        plt.figure(figsize=(7,9))
        plt.plot(golpes, prof_mm, marker='o', color='darkblue')

        plt.gca().invert_yaxis()
        plt.xlabel("Golpes")
        plt.ylabel("Profundidad (mm)")
        plt.title("Ensayo DCP")
        plt.grid()

        # Etiquetas CBR en puntos
        for i in range(1, len(golpes)):
            plt.text(
                golpes[i],
                prof_mm[i],
                f"CBR={cbr[i-1]:.1f}%",
                fontsize=8,
                color='red',
                ha='left',
                va='bottom'
            )

        # Guardar gráfico
        plt.savefig("static/grafico.png")
        plt.close()

        return render_template(
            "resultado.html",
            promedio=round(cbr_prom,2),
            desviacion=round(cbr_std,2),
            tabla=tabla
        )

    return render_template("index.html")

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
