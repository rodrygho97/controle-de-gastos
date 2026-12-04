"""Controle de gastos: registro de receitas e despesas em CSV.

O arquivo CSV tem as colunas: data, tipo, valor, categoria, descricao.
- data: ``YYYY-MM-DD``
- tipo: ``receita`` ou ``despesa``
- valor: número positivo; o sinal é dado pelo tipo.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

CABECALHO = ["data", "tipo", "valor", "categoria", "descricao"]
TIPOS_VALIDOS = {"receita", "despesa"}


def validar_data(data_str: str) -> date:
    """Valida uma data no formato YYYY-MM-DD e a devolve como ``date``.

    Raises:
        ValueError: se o formato for inválido.
    """
    try:
        return date.fromisoformat(data_str)
    except ValueError as exc:
        raise ValueError("Data inválida. Use o formato YYYY-MM-DD.") from exc


def validar_transacao(tipo: str, valor: float) -> None:
    """Valida o tipo e o valor de uma transação.

    Raises:
        ValueError: se o tipo for desconhecido ou o valor não for positivo.
    """
    if tipo not in TIPOS_VALIDOS:
        raise ValueError(f"Tipo inválido: {tipo!r}. Use 'receita' ou 'despesa'.")
    if valor <= 0:
        raise ValueError("O valor deve ser maior que zero.")


def adicionar_transacao(
    caminho: str | Path,
    tipo: str,
    valor: float,
    categoria: str,
    descricao: str = "",
    data: str | None = None,
) -> dict:
    """Adiciona uma transação ao arquivo CSV e devolve a linha registrada.

    Cria o arquivo com cabeçalho caso ele ainda não exista.
    """
    validar_transacao(tipo, valor)
    data_registro = validar_data(data) if data else date.today()

    caminho = Path(caminho)
    existe = caminho.exists() and caminho.stat().st_size > 0

    with caminho.open("a", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CABECALHO)
        if not existe:
            escritor.writeheader()
        linha = {
            "data": data_registro.isoformat(),
            "tipo": tipo,
            "valor": f"{valor:.2f}",
            "categoria": categoria.strip(),
            "descricao": descricao.strip(),
        }
        escritor.writerow(linha)
    return linha


def carregar_transacoes(caminho: str | Path) -> list[dict]:
    """Lê o CSV e devolve as transações como uma lista de dicionários."""
    caminho = Path(caminho)
    if not caminho.exists():
        return []
    with caminho.open(newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def calcular_totais(transacoes: list[dict]) -> dict[str, float]:
    """Calcula receitas, despesas e saldo de uma lista de transações."""
    receitas = sum(
        float(t["valor"]) for t in transacoes if t["tipo"] == "receita"
    )
    despesas = sum(
        float(t["valor"]) for t in transacoes if t["tipo"] == "despesa"
    )
    return {"receitas": receitas, "despesas": despesas, "saldo": receitas - despesas}


def resumo_por_categoria(transacoes: list[dict]) -> dict[str, float]:
    """Devolve o saldo líquido (receitas - despesas) por categoria."""
    resumo: dict[str, float] = defaultdict(float)
    for transacao in transacoes:
        valor = float(transacao["valor"])
        sinal = 1 if transacao["tipo"] == "receita" else -1
        resumo[transacao["categoria"]] += sinal * valor
    return dict(sorted(resumo.items()))


def resumo_por_mes(transacoes: list[dict]) -> dict[str, dict[str, float]]:
    """Devolve receitas, despesas e saldo por mês (``YYYY-MM``)."""
    resumo: dict[str, dict[str, float]] = {}
    for transacao in transacoes:
        mes = transacao["data"][:7]
        entrada = resumo.setdefault(
            mes, {"receitas": 0.0, "despesas": 0.0, "saldo": 0.0}
        )
        valor = float(transacao["valor"])
        if transacao["tipo"] == "receita":
            entrada["receitas"] += valor
        else:
            entrada["despesas"] += valor
        entrada["saldo"] = entrada["receitas"] - entrada["despesas"]
    return dict(sorted(resumo.items()))
