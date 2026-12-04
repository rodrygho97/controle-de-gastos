# Controle de Gastos

CLI em Python para registrar receitas e despesas em um arquivo CSV e gerar
relatórios por categoria e por mês.

## Objetivo

Praticar manipulação de arquivos CSV, validação de dados, organização do
código em módulos e testes automatizados — tudo com a biblioteca padrão do
Python, sem dependências externas.

## Como instalar

```bash
# Python 3.10 ou superior
python -m venv .venv
source .venv/bin/activate  # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Como usar

```bash
# Registrar uma despesa
python main.py adicionar --tipo despesa --valor 45.90 --categoria Alimentação --descricao "Supermercado"

# Registrar uma receita (a data padrão é hoje; use --data YYYY-MM-DD para outra data)
python main.py adicionar --tipo receita --valor 3000 --categoria Salário --data 2026-11-05

# Listar todas as transações
python main.py listar

# Resumo por categoria
python main.py resumo --por categoria

# Resumo por mês
python main.py resumo --por mes
```

Os dados são salvos em `gastos.csv` no diretório atual. Para testar com os
dados de exemplo sem alterar o seu arquivo:

```bash
python main.py --arquivo dados_exemplo.csv resumo --por categoria
```

## Estrutura do projeto

```
controle-de-gastos/
├── README.md               # este arquivo
├── requirements.txt        # dependências (só pytest, para os testes)
├── .gitignore
├── controle_gastos.py      # lógica: validação, leitura/escrita do CSV e resumos
├── main.py                 # interface de linha de comando (argparse)
├── test_controle_gastos.py # testes com pytest
└── dados_exemplo.csv       # dados de exemplo
```

## Como rodar os testes

```bash
python -m pytest -v
```
