from flask import Flask, render_template, request, redirect, url_for, send_file
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)

ARQUIVO_RECEITAS = "receitas.txt"
CONFIG_MEDICO = "config_medico.txt"

def carregar_config_medico():
    if os.path.exists(CONFIG_MEDICO):
        with open(CONFIG_MEDICO, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            if len(linhas) >= 3:
                return {"nome": linhas[0].strip(), "crm": linhas[1].strip(), "especialidade": linhas[2].strip()}
    return {"nome": "", "crm": "", "especialidade": ""}

def salvar_config_medico(nome, crm, especialidade):
    with open(CONFIG_MEDICO, "w", encoding="utf-8") as f:
        f.write(f"{nome}\n{crm}\n{especialidade}\n")

def buscar_receita(sintomas):
    sintomas = sintomas.lower().strip()
    if os.path.exists(ARQUIVO_RECEITAS):
        with open(ARQUIVO_RECEITAS, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            for i in range(0, len(linhas), 2):
                if linhas[i].strip().lower() == sintomas:
                    return linhas[i+1].strip()
    return None

def salvar_receita(sintomas, receita):
    with open(ARQUIVO_RECEITAS, "a", encoding="utf-8") as f:
        f.write(f"{sintomas}\n{receita}\n")

def gerar_pdf(receita_texto, medico):
    nome_pdf = "receita_medica.pdf"
    c = canvas.Canvas(nome_pdf, pagesize=A4)
    largura, altura = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, altura - 50, "Receita Médica")

    c.setFont("Helvetica", 12)
    c.drawString(50, altura - 80, f"Médico: {medico['nome']}")
    c.drawString(50, altura - 100, f"CRM: {medico['crm']}")
    c.drawString(50, altura - 120, f"Especialidade: {medico['especialidade']}")

    c.drawString(50, altura - 160, "Prescrição:")
    texto_y = altura - 180
    for linha in receita_texto.split("\n"):
        c.drawString(60, texto_y, linha)
        texto_y -= 15

    c.save()
    return nome_pdf

@app.route("/", methods=["GET", "POST"])
def index():
    medico = carregar_config_medico()
    if request.method == "POST":
        sintomas = request.form["sintomas"]
        receita = buscar_receita(sintomas)
        if receita:
            nome_pdf = gerar_pdf(receita, medico)
            return send_file(nome_pdf, as_attachment=True)
        else:
            return redirect(url_for("add_receita", sintomas=sintomas))
    return render_template("index.html")

@app.route("/add_receita", methods=["GET", "POST"])
def add_receita():
    sintomas = request.args.get("sintomas", "")
    if request.method == "POST":
        sintomas = request.form["sintomas"]
        receita = request.form["receita"]
        salvar_receita(sintomas, receita)
        return redirect(url_for("index"))
    return render_template("add_receita.html", sintomas=sintomas)

@app.route("/config_medico", methods=["GET", "POST"])
def config_medico():
    if request.method == "POST":
        nome = request.form["nome"]
        crm = request.form["crm"]
        especialidade = request.form["especialidade"]
        salvar_config_medico(nome, crm, especialidade)
        return redirect(url_for("index"))
    medico = carregar_config_medico()
    return render_template("config_medico.html", medico=medico)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
