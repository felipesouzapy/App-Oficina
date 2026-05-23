from flask import Flask, render_template, request, redirect
import json
import os
from datetime import datetime

app = Flask(__name__)

ARQUIVO = "dados.json"

# CRIAR ARQUIVO
if not os.path.exists(ARQUIVO):
    dados_iniciais = {
        "entradas": [],
        "saidas": []
    }

    with open(ARQUIVO, "w") as arquivo:
        json.dump(dados_iniciais, arquivo)

# CARREGAR
def carregar_dados():
    with open(ARQUIVO, "r") as arquivo:
        return json.load(arquivo)

# SALVAR
def salvar_dados(dados):
    with open(ARQUIVO, "w") as arquivo:
        json.dump(dados, arquivo, indent=4)

# FORMATAR DATA (CORRETO)
def formatar_data(data):
    try:
        return datetime.strptime(data, "%Y-%m-%d").strftime("%d/%m/%Y")
    except:
        return data

# HOME
@app.route("/")
def index():

    dados = carregar_dados()

    entradas = dados["entradas"]
    saidas = dados["saidas"]

    total_entradas = sum(i["valor"] for i in entradas)
    total_saidas = sum(i["valor"] for i in saidas)

    lucro = total_entradas - total_saidas

    return render_template(
        "index.html",
        entradas=entradas,
        saidas=saidas,
        total_entradas=total_entradas,
        total_saidas=total_saidas,
        lucro=lucro
    )

# ENTRADA
@app.route("/adicionar_entrada", methods=["POST"])
def adicionar_entrada():

    dados = carregar_dados()

    dados["entradas"].append({
        "cliente": request.form["cliente"],
        "veiculo": request.form["veiculo"],
        "servico": request.form["servico"],
        "mecanico": request.form["mecanico"],
        "pagamento": request.form["pagamento"],
        "valor": float(request.form["valor"]),
        "data": formatar_data(request.form["data"])
    })

    salvar_dados(dados)
    return redirect("/")

# SAÍDA
@app.route("/adicionar_saida", methods=["POST"])
def adicionar_saida():

    dados = carregar_dados()

    dados["saidas"].append({
        "descricao": request.form["descricao"],
        "tipo": request.form["tipo"],
        "funcionario": request.form.get("funcionario", ""),
        "valor": float(request.form["valor"]),
        "data": formatar_data(request.form["data"])
    })

    salvar_dados(dados)
    return redirect("/")

# APAGAR SERVIÇOS
@app.route("/apagar_servicos", methods=["POST"])
def apagar_servicos():

    dados = carregar_dados()

    selecionados = request.form.getlist("servicos")
    selecionados = [int(i) for i in selecionados]

    dados["entradas"] = [
        item for i, item in enumerate(dados["entradas"])
        if i not in selecionados
    ]

    salvar_dados(dados)
    return redirect("/")

# APAGAR SAÍDAS
@app.route("/apagar_saidas", methods=["POST"])
def apagar_saidas():

    dados = carregar_dados()

    selecionados = request.form.getlist("saidas")
    selecionados = [int(i) for i in selecionados]

    dados["saidas"] = [
        item for i, item in enumerate(dados["saidas"])
        if i not in selecionados
    ]

    salvar_dados(dados)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)