
from flask import Flask, render_template, request, redirect, session
import sqlite3
import uuid
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

app = Flask(__name__)
app.secret_key = "laboratorio_secret"

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS solicitudes (
        codigo TEXT,
        nombre TEXT,
        correo TEXT,
        analisis TEXT,
        total REAL,
        resultado TEXT
    )''')
    conn.commit()
    conn.close()

init_db()

precios = {
    "Fertilidad Completa": 450,
    "pH y Conductividad": 200,
    "Textura del Suelo": 300,
    "Materia Orgánica": 250,
    "Nitrógeno Disponible": 280,
    "Fósforo Disponible": 280,
    "Potasio Intercambiable": 280,
    "Calidad de Agua para Riego": 500
}

@app.route("/")
def index():
    return render_template("index.html", precios=precios)

@app.route("/solicitar", methods=["POST"])
def solicitar():
    nombre = request.form["nombre"]
    correo = request.form["correo"]
    analisis = request.form.getlist("analisis")
    total = sum(precios[a] for a in analisis)
    codigo = str(uuid.uuid4())[:8]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("INSERT INTO solicitudes VALUES (?, ?, ?, ?, ?, ?)",
              (codigo, nombre, correo, ", ".join(analisis), total, "En proceso"))
    conn.commit()
    conn.close()

    return render_template("confirmacion.html", codigo=codigo, total=total)

@app.route("/consultar", methods=["POST"])
def consultar():
    codigo = request.form["codigo"]
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM solicitudes WHERE codigo=?", (codigo,))
    data = c.fetchone()
    conn.close()
    return render_template("resultado.html", data=data)

@app.route("/admin")
def admin():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM solicitudes")
    data = c.fetchall()
    conn.close()
    return render_template("admin.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)
