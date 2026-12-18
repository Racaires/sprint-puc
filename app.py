import sqlite3
from flask_swagger_ui import get_swaggerui_blueprint
from datetime import date
from contextlib import closing
from flask import Flask,request

app = Flask(__name__)

swagger = get_swaggerui_blueprint(
    "/docs",
    "/static/openapi.yaml",
    config={"app_name": "Bellfit API", 
            "validatorUrl": None
            }
)
app.register_blueprint(swagger)
@app.after_request
def permitir_front_local(resposta):
    if  request.headers.get("Origin") == "null" and (
        request.path == "/clientes" or request.path.startswith("/clientes/") ):
        resposta.headers["Access-Control-Allow-Origin"] = "null"
        resposta.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, OPTIONS"
        resposta.headers["Access-Control-Allow-Headers"] = "Content-Type"
        resposta.vary.add("Origin")
    return resposta

@app.get("/clientes")
def listar_clientes():
    with closing(sqlite3.connect("bellfit.db")) as conexao:
        conexao.row_factory = sqlite3.Row
        registros = conexao.execute(
            "SELECT id, nome_completo, email,cpf,telefone FROM clientes ORDER BY id"
        ).fetchall()

    clientes = []
    for registro in registros:
        clientes.append(dict(registro))

    return clientes

@app.post("/clientes")
def cadastrar_cliente():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"erro": "Envie os dados em JSON."}, 400

    campos_obrigatorios = (
        "cpf", "nome_completo", "data_nascimento", "telefone", "email",
        "cep", "uf", "cidade", "bairro", "logradouro", "numero",
    )

    valores = {}
    for campo in campos_obrigatorios:
        valor = dados.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            return {"erro": f"Preencha o campo {campo}."}, 400
        valores[campo] = valor.strip()

    for campo, tamanho in (("cpf", 11), ("cep", 8)):
        digitos = valores[campo].replace(".", "").replace("-", "")
        if len(digitos) != tamanho or not digitos.isascii() or not digitos.isdigit():
            return {"erro": f"O campo {campo} deve ter {tamanho} dígitos."}, 400
        valores[campo] = digitos

    hoje = date.today()
    try:
        nascimento = date.fromisoformat(valores["data_nascimento"])
    except ValueError:
        return {"erro": "Data de nascimento inválida."}, 400

    if nascimento > hoje:
        return {"erro": "A data de nascimento deve ser hoje ou anterior."}, 400

    complemento = dados.get("complemento")
    if complemento is not None and not isinstance(complemento, str):
        return {"erro": "O complemento deve ser um texto."}, 400

    valores["complemento"] = (complemento or "").strip() or None
    valores["data_nascimento"] = nascimento.isoformat()
    valores["data_cadastro"] = hoje.isoformat()

    with closing(sqlite3.connect("bellfit.db")) as conexao:
        resultado = conexao.execute("""
            INSERT INTO clientes (
                cpf, nome_completo, data_nascimento, telefone, email,
                cep, uf, cidade, bairro, logradouro, numero,
                data_cadastro, complemento
            ) VALUES (
                :cpf, :nome_completo, :data_nascimento, :telefone, :email,
                :cep, :uf, :cidade, :bairro, :logradouro, :numero,
                :data_cadastro, :complemento
            )
            ON CONFLICT(cpf) DO NOTHING
        """, valores)

        if resultado.rowcount == 0:
            return {"erro": "CPF já cadastrado."}, 409

        conexao.commit()
        cliente_id = resultado.lastrowid

    return {"id": cliente_id, "nome_completo": valores["nome_completo"], "cpf": valores["cpf"]}, 201

@app.get("/clientes/<int:cliente_id>")
def buscar_cliente(cliente_id):

    with closing(sqlite3.connect("bellfit.db")) as conexao:
        conexao.row_factory = sqlite3.Row

        cliente = conexao.execute(
            "SELECT id, nome_completo, telefone,email,cidade,bairro,uf,data_cadastro FROM clientes WHERE id = ?",
            (cliente_id,)
        ).fetchone()

    if cliente is None:
        return {"erro": "Cliente não encontrado."}, 404

    return dict(cliente)

@app.patch("/clientes/<int:cliente_id>/telefone")
def editar_telefone(cliente_id):

    dados = request.get_json(silent=True)

    telefone = dados.get("telefone") if isinstance(dados, dict) else None

    if not isinstance(telefone, str) or not telefone.strip():
        return {"erro": "Informe o telefone."}, 400

    with closing(sqlite3.connect("bellfit.db")) as conexao:

        resultado = conexao.execute(
            "UPDATE clientes SET telefone = ? WHERE id = ?",
            (telefone.strip(), cliente_id)
        )

        if resultado.rowcount == 0:
            return {"erro": "Cliente não Encontrado."}, 404

        conexao.commit()

    return {"mensagem": "Telefone atualizado."}, 200