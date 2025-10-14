from flask import Flask, render_template, request, redirect, session, send_from_directory
from business.logic import checkUserPass
from decimal import Decimal, InvalidOperation
import os
import json

app = Flask(__name__, template_folder="./templates")
app.secret_key = os.getenv("COOKIES_SECRET_KEY")


@app.route("/", methods=['GET', 'POST'])
def index():
    error = False
    with open("textEsp.json", "r", encoding="utf-8") as f:
        text = json.load(f)

    if request.method == 'GET':
        return render_template("login.html", error=error, text=text)
    if request.method == 'POST':
        user = request.form["username"]
        pwd = request.form["password"]
        if checkUserPass(user, pwd):
            session['logged_in'] = True
            session['user'] = user
            return redirect("/accounts")
        else:
            error = True
            return render_template("login.html", error=error, text=text)


@app.route("/welcome", methods=['GET'])
def welcome():
    try:
        if session['logged_in']:
            welcomeText = "<h1>Bienvenido a la aplicacion</h1>"
            return render_template("welcome.html", welcomeText=welcomeText)
        else:
            return redirect("/")
    except KeyError:
        return redirect("/")


@app.route("/logout", methods=['GET'])
def logout():
    session.clear()
    return redirect("/")

@app.route("/favicon.ico")
def favicon():
    return send_from_directory(
        app.static_folder, 'favicon.ico', mimetype='image/vnd.microsoft.icon'
    )


@app.route("/accounts", methods=["GET"])
def new_account():
    return render_template("accounts.html")


@app.route("/guardarCuenta", methods=["POST"])
def cuenta():
    moneda = (request.form.get("currency") or "").strip().upper()
    monto = request.form.get("amount")

    try:
        with open("currencies.json", "r", encoding="utf-8") as f:
            monedas_validas = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return render_template("accounts.html", error="No se pudieron cargar las monedas")

    if not moneda:
        return render_template("accounts.html", error="Debe ingresar una moneda")

    if moneda not in monedas_validas:
        return render_template("accounts.html", error="La moneda ingresada no es válida")

    try:
        monto = Decimal(monto)
    except InvalidOperation:
        return render_template("accounts.html", error="El monto ingresado no es válido")

    try:
        with open("accounts.json", "r", encoding="utf-8") as f:
            cuentas = json.load(f)
    except FileNotFoundError:
        cuentas = {}

    if moneda in cuentas:
        return render_template("accounts.html", error="Esa cuenta ya existe")

    cuentas[moneda] = float(monto)
    with open("accounts.json", "w", encoding="utf-8") as f:
        json.dump(cuentas, f, indent=4)

    return render_template("accounts.html", error="Cuenta creada exitosamente")

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=8000)