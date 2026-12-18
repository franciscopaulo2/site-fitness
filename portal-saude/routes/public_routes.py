from flask import Blueprint, render_template, request

from services import saude_service as saude

public_bp = Blueprint("public", __name__)

EQUIPE = ["Aluno Um", "Aluno Dois", "Aluno Três"]


@public_bp.get("/")
def index():
    return render_template("index.html")


@public_bp.get("/sobre")
def sobre():
    return render_template("sobre.html", equipe=EQUIPE)


@public_bp.post("/calcular")
def calcular():
    """Calculadora pública: mostra o resultado sem gravar nada no Firestore."""
    f = request.form
    try:
        peso = float(f["peso"].replace(",", "."))
        altura = float(f["altura"].replace(",", "."))
        idade = int(f["idade"])
        sexo = int(f["sexo"])
        if min(peso, altura, idade) <= 0 or sexo not in (0, 1):
            raise ValueError
        if altura > 3:
            altura /= 100
    except (KeyError, ValueError):
        return render_template("index.html", erro="Preencha peso, altura, idade e sexo com valores válidos."), 400
    return render_template("index.html", resultado=saude.analisar(peso, altura, idade, sexo),
                           entrada={"peso": peso, "altura": altura, "idade": idade, "sexo": sexo})
