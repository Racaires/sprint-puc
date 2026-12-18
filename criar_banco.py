import sqlite3

conexao = sqlite3.connect('bellfit.db')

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


conexao.commit()
conexao.close()

