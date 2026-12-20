# BellFit API

## Descrição do projeto

O Projeto foi pensado em Desenvolver um sistema basico para uma academia de bairro conseguir se organizar e controlar as informaçoes de seus clientes

## Objetivo

Organização de clientes e itens da academia

## Tecnologias utilizadas

- Python 3.14
- Flask
- SQLite
- Swagger UI
- OpenAPI 3.0.3
- Waitress 3.0.2

## Requisitos

Devido ao projeto ter sido desenvolvido e testado com Python 3.14
Se faz necessario instalar o Python e o gerenciador de pacotes pip instalados.

## Instalação

Abra o PowerShell na pasta do projeto.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe criar_banco.py
.\.venv\Scripts\python.exe -m flask --app app run
```

localização do Swagger http://127.0.0.1:5000/docs/

## Criação do banco de dados

.\.venv\Scripts\python.exe criar_banco.py

## Execução da API

Integração com `fetch()` (desenvolvimento local)

A API **BellFit - Clientes** (OAS 3.0, especificação em `/static/openapi.yaml`) troca dados em **JSON** sobre HTTP. Em ambiente local, utilize `http://127.0.0.1:5000` como URL base.

## Documentação Swagger

http://127.0.0.1:5000/docs/

## Rotas disponíveis

| Método | Rota                            | Funcionalidade     |
| ------ | ------------------------------- | ------------------ |
| GET    | /clientes                       | Listar clientes    |
| POST   | /clientes                       | Cadastrar cliente  |
| GET    | /clientes/{cliente_id}          | Buscar cliente     |
| PATCH  | /clientes/{cliente_id}/telefone | Atualizar telefone |
