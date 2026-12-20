# BellFit - API

## Sobre o projeto

O BellFit é um sistema desenvolvido para auxiliar academias
de pequeno porte no gerenciamento de clientes e planos.

O projeto foi desenvolvido como MVP (Minimum Viable Product)
para a disciplina de Desenvolvimento Full Stack Básico,
da pós-graduação em Engenharia de Software da PUC-Rio.

A proposta é centralizar as informações dos clientes e facilitar
as atividades diárias da recepção da academia.

## Funcionalidades

- Cadastro de clientes.
- Validação de campos obrigatórios.
- Verificação de CPF duplicado.
- Consulta individual de clientes.
- Listagem de clientes.
- Atualização de telefone.
- Cadastro e renovação de planos.
- Cálculo automático de descontos.
- Cálculo de vencimentos e dias restantes.
- Identificação de acompanhamento por personal trainer.

## Tecnologias utilizadas

- Python 3.14
- Flask
- SQLite
- Swagger UI
- OpenAPI 3.0.3
- Waitress 3.0.2

## Estrutura do projeto

- app.py - Implementação da API e regras de negócio.
- criar_banco.py - Criação das tabelas do banco de dados.
- requirements.txt - Dependências do projeto.
- static/openapi.yaml - Documentação das operações da API.
- README.md - Documentação do projeto.

## Pré-requisitos

- Python 3.14
- pip
- Git, caso utilize a clonagem do repositório

## Instalação

Clone o repositório utilizando o PowerShell.

```powershell
git clone https://github.com/Racaires/sprint-puc.git bellfit-api

Set-Location bellfit-api
```

### Criação do ambiente virtual

```powershell
py -m venv .venv
```

### Instalação das dependências

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Criação do banco de dados

```powershell
.\.venv\Scripts\python.exe criar_banco.py
```

O banco SQLite será criado automaticamente com o nome
bellfit.db, caso ainda não exista.

### Execução da aplicação

```powershell
.\.venv\Scripts\python.exe -m flask --app app run
```

A API estará disponível em:

http://127.0.0.1:5000/clientes

## Documentação da API

A documentação interativa foi desenvolvida utilizando
Swagger UI e OpenAPI.

Acesse:

http://127.0.0.1:5000/docs/

## Operações disponíveis

| Método | Rota                            | Funcionalidade     |
| ------ | ------------------------------- | ------------------ |
| GET    | /clientes                       | Listar clientes    |
| POST   | /clientes                       | Cadastrar cliente  |
| GET    | /clientes/{cliente_id}          | Consultar cliente  |
| PATCH  | /clientes/{cliente_id}/telefone | Atualizar telefone |
| PATCH  | /clientes/{cliente_id}/plano    | Gerenciar plano    |

## Banco de dados

O projeto utiliza SQLite para armazenamento das informações.

### Tabela clientes

Responsável pelo armazenamento dos dados cadastrais,
informações de contato, endereço e data de cadastro.

### Tabela planos_clientes

Responsável pelo armazenamento do plano atual do cliente,
valor, vencimento e indicação de acompanhamento por personal.

A tabela utiliza uma chave estrangeira para estabelecer
o relacionamento com a tabela de clientes.

### Tabela aparelhos

Estrutura preparada para uma futura funcionalidade de
controle dos equipamentos da academia.

## Regras de negócio

O valor base da mensalidade é de R$ 300,00.

| Plano                         | Benefício       | Valor total |
| ----------------------------- | --------------- | ----------- |
| Mensal                        | Valor padrão    | R$ 300,00   |
| Trimestral                    | 5% de desconto  | R$ 855,00   |
| Semestral                     | 10% de desconto | R$ 1.620,00 |
| Anual na primeira contratação | 1 mês gratuito  | R$ 3.300,00 |
| Renovação anual               | Valor integral  | R$ 3.600,00 |

Os valores são calculados pelo back-end e armazenados
em centavos.

O sistema calcula automaticamente a data de vencimento
e classifica a situação do plano.

- Ativo
- Vence hoje
- Vencido

## Integração com o front-end

A comunicação é realizada através de requisições HTTP,
utilizando o formato JSON.

O front-end está disponível em um repositório separado.

https://github.com/Racaires/sprint-puc-front

## Melhorias futuras

- Autenticação de funcionários.
- Gerenciamento de equipamentos.
- Agendamento de atividades.
- Cadastro de personal trainers.
- Controle financeiro.
- Histórico de pagamentos.

## Autor

Rafael Lobo Caires

GitHub: https://github.com/Racaires
