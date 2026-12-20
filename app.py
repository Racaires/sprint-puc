import sqlite3
import os   
from flask_swagger_ui import get_swaggerui_blueprint
from datetime import date
from contextlib import closing
from flask import Flask,request
from pathlib import Path
from flask import send_from_directory
from calendar import monthrange

BANCO = "demo.db" if os.getenv("BELLFIT_DEMO") == "1" else "bellfit.db"
app = Flask(__name__)
FRONT = Path(app.root_path).parent / "bellfit-front"


@app.get("/")
@app.get("/style.css")
@app.get("/app.js")
def pagina():
    arquivo = request.path.lstrip("/") or "index.html"

    return send_from_directory(FRONT, arquivo)


@app.get("/imagens/<arquivo>")
def imagem(arquivo):
    return send_from_directory(FRONT / "imagens", arquivo)      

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
    if (
        request.remote_addr == "127.0.0.1"
        and request.headers.get("Origin") == "null"
        and (
            request.path == "/clientes"
            or request.path.startswith("/clientes/")
        )
    ):
        resposta.headers["Access-Control-Allow-Origin"] = "null"
        resposta.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, OPTIONS"
        resposta.headers["Access-Control-Allow-Headers"] = "Content-Type"

    resposta.vary.add("Origin")
    return resposta

def resumo_plano(r):
    if r is None or r["nome"] is None:
        return None

    dias = (
        date.fromisoformat(r["vencimento"]) - date.today()
    ).days

    situacao = "Ativo"

    if dias < 0:
        situacao = "Vencido"

    elif dias == 0:
        situacao = "Vence hoje"

    return {
        "nome": r["nome"],
        "valor_centavos": r["valor_centavos"],
        "vencimento": r["vencimento"],
        "tem_personal": bool(r["tem_personal"]),
        "dias_restantes": max(0, dias),
        "situacao": situacao
    }


@app.get("/clientes")
def listar_clientes():

    with closing(sqlite3.connect(BANCO)) as conexao:
        conexao.row_factory = sqlite3.Row

        registros = conexao.execute("""
            SELECT
                c.id,
                c.nome_completo,
                c.email,
                c.telefone,
                c.cidade,
                c.uf,
                c.data_cadastro,
                p.nome,
                p.valor_centavos,
                p.vencimento,
                p.tem_personal

            FROM clientes c

            LEFT JOIN planos_clientes p
                ON p.cliente_id = c.id

            ORDER BY c.id
        """).fetchall()

    campos = (
        "id", "nome_completo", "email",
        "telefone", "cidade", "uf", "data_cadastro"
    )

    clientes = []

    for r in registros:
        cliente = {campo: r[campo] for campo in campos}
        cliente["plano"] = resumo_plano(r)

        clientes.append(cliente)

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

    with closing(sqlite3.connect(BANCO)) as conexao:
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
def opcoes_plano(atual):
    base = date.today()

    if atual:
        base = max(
            base,
            date.fromisoformat(atual["vencimento"])
        )

    mensal = 30000

    planos = {
        "Mensal": (1, mensal),
        "Trimestral": (3, mensal * 3 * 95 // 100),
        "Semestral": (6, mensal * 6 * 90 // 100),
        "Anual": (12, mensal * (12 if atual else 11)),
    }

    opcoes = {}

    for nome, (meses, total) in planos.items():
        anos, indice = divmod(base.month - 1 + meses, 12)

        ano, mes = base.year + anos, indice + 1

        dia = min(base.day, monthrange(ano, mes)[1])

        opcoes[nome] = {
            "valor_centavos": total,
            "vencimento": date(ano, mes, dia).isoformat()
        }

    return opcoes
@app.get("/clientes/<int:cliente_id>")
def buscar_cliente(cliente_id):

    with closing(sqlite3.connect(BANCO)) as conexao:    
        conexao.row_factory = sqlite3.Row

        cliente = conexao.execute(
            "SELECT id, nome_completo, telefone,email,cidade,bairro,uf,data_cadastro FROM clientes WHERE id = ?",
            (cliente_id,)
        ).fetchone()
        plano = conexao.execute("""
            SELECT nome, valor_centavos, vencimento, tem_personal
            FROM planos_clientes
            WHERE cliente_id = ?
        """, (cliente_id,)).fetchone()

    if cliente is None:
        return {"erro": "Cliente não encontrado."}, 404

    ficha = dict(cliente)
    ficha["plano"] = resumo_plano(plano)
    ficha["opcoes"] = opcoes_plano(plano)

    return ficha

@app.patch("/clientes/<int:cliente_id>/telefone")
def editar_telefone(cliente_id):

    dados = request.get_json(silent=True)

    telefone = dados.get("telefone") if isinstance(dados, dict) else None

    if not isinstance(telefone, str) or not telefone.strip():
        return {"erro": "Informe o telefone."}, 400

    with closing(sqlite3.connect(BANCO)) as conexao:

        resultado = conexao.execute(
            "UPDATE clientes SET telefone = ? WHERE id = ?",
            (telefone.strip(), cliente_id)
        )

        if resultado.rowcount == 0:
            return {"erro": "Cliente não Encontrado."}, 404

        conexao.commit()

    return {"mensagem": "Telefone atualizado."}, 200

@app.patch("/clientes/<int:cliente_id>/plano")
def salvar_plano(cliente_id):

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return {"erro": "Envie um objeto JSON."}, 400

    nome = dados.get("nome")
    personal = dados.get("tem_personal")

    if not isinstance(nome, str) or type(personal) is not bool:
        return {"erro": "Informe plano e personal."}, 400

    with closing(sqlite3.connect(BANCO)) as conexao:
        conexao.row_factory = sqlite3.Row

        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.execute("BEGIN IMMEDIATE")

        if not conexao.execute(
            "SELECT 1 FROM clientes WHERE id = ?",
            (cliente_id,)
        ).fetchone():
            return {"erro": "Cliente inexistente."}, 404

        atual = conexao.execute(
            "SELECT * FROM planos_clientes WHERE cliente_id = ?",
            (cliente_id,)
        ).fetchone()

        if nome == "Manter" and atual:
            opcao = atual
            nome = atual["nome"]

        else:
            opcao = opcoes_plano(atual).get(nome)

        if not opcao:
            return {"erro": "Plano inválido."}, 400

        if dados.get("vencimento") != opcao["vencimento"]:
            return {"erro": "Consulte a ficha novamente."}, 409

        valor = opcao["valor_centavos"]
        fim = date.fromisoformat(opcao["vencimento"])

    
        conexao.execute("""
            INSERT INTO planos_clientes (
                cliente_id, nome, valor_centavos,
                vencimento, tem_personal
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(cliente_id) DO UPDATE SET
                nome = excluded.nome,
                valor_centavos = excluded.valor_centavos,
                vencimento = excluded.vencimento,
                tem_personal = excluded.tem_personal
        """, (
            cliente_id,
            nome.strip(),
            valor,
            fim.isoformat(),
            personal
        ))

        conexao.commit()

    return buscar_cliente(cliente_id)