import sqlite3
import os

BANCO = "demo.db" if os.getenv("BELLFIT_DEMO") == "1" else "bellfit.db"
conexao = sqlite3.connect(BANCO)

conexao.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY,
        cpf TEXT NOT NULL UNIQUE,
        nome_completo TEXT NOT NULL,
        data_nascimento TEXT NOT NULL,
        telefone TEXT NOT NULL,
        email TEXT NOT NULL,
        cep TEXT NOT NULL,
        uf TEXT NOT NULL,
        cidade TEXT NOT NULL,
        bairro TEXT NOT NULL,
        logradouro TEXT NOT NULL,
        numero TEXT NOT NULL, 
        data_cadastro TEXT NOT NULL,
        complemento TEXT
    )
""")
conexao.execute("""
    CREATE TABLE IF NOT EXISTS aparelhos (
        id INTEGER PRIMARY KEY,
        serial_id TEXT NOT NULL UNIQUE,
        nome TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'disponivel'
            CHECK (status IN ('disponivel', 'quebrado', 'interditado'))
    )
""")        
conexao.execute("""
    CREATE TABLE IF NOT EXISTS planos_clientes (
        cliente_id INTEGER PRIMARY KEY REFERENCES clientes(id),
        nome TEXT NOT NULL,
        valor_centavos INTEGER NOT NULL CHECK (valor_centavos >= 0),
        vencimento TEXT NOT NULL,
        tem_personal INTEGER NOT NULL CHECK (tem_personal IN (0, 1))
    )
""")
conexao.commit()
conexao.close()

