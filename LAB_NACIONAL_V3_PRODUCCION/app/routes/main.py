
from flask import Blueprint, render_template, request, redirect
from flask_login import login_required
from ..models import Solicitud
from .. import db
import uuid

main = Blueprint("main", __name__)

@main.route("/")
def index():
    return render_template("index.html")

@main.route("/dashboard")
@login_required
def dashboard():
    solicitudes = Solicitud.query.all()
    return render_template("dashboard.html", solicitudes=solicitudes)

@main.route("/solicitar", methods=["POST"])
def solicitar():
    nombre = request.form["nombre"]
    analisis = request.form["analisis"]
    total = float(request.form["total"])
    codigo = str(uuid.uuid4())[:8]

    solicitud = Solicitud(
        codigo=codigo,
        nombre=nombre,
        analisis=analisis,
        total=total
    )
    db.session.add(solicitud)
    db.session.commit()

    return f"Solicitud creada. Código: {codigo}"
