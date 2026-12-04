"""CLI do controle de gastos.

Uso:
    python main.py adicionar --tipo despesa --valor 45.90 --categoria Alimentação --descricao "Supermercado"
    python main.py listar
    python main.py resumo --por categoria
    python main.py resumo --por mes
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from controle_gastos import (
    adicionar_transacao,
    calcular_totais,
    carregar_transacoes,
    resumo_por_categoria,
    resumo_por_mes,
)

ARQUIVO_PADRAO = "gastos.csv"


def criar_parser() -> argparse.ArgumentParser:
    """Cria o parser de argumentos da CLI."""
    parser = argparse.ArgumentParser(
        description="Controle de gastos: registre receitas e despesas em CSV."
    )
    parser.add_argument(
        "--arquivo",
        default=ARQUIVO_PADRAO,
        help=f"Arquivo CSV de dados (padrão: {ARQUIVO_PADRAO}).",
    )
    subparsers = parser.add_subparsers(dest="comando", required=True)

    adicionar = subparsers.add_parser("adicionar", help="Adiciona uma transação.")
    adicionar.add_argument("--tipo", required=True, choices=["receita", "despesa"])
    adicionar.add_argument("--valor", required=True, type=float)
    adicionar.add_argument("--categoria", required=True)
    adicionar.add_argument("--descricao", default="")
    adicionar.add_argument("--data", default=None, help="Data YYYY-MM-DD (padrão: hoje).")

    subparsers.add_parser("listar", help="Lista todas as transações.")

    resumo = subparsers.add_parser("resumo", help="Mostra um resumo.")
    resumo.add_argument("--por", required=True, choices=["categoria", "mes"])

    return parser


def main(argv: list[str] | None = None) -> int:
    """Ponto de entrada da CLI. Devolve 0 em caso de sucesso."""
    args = criar_parser().parse_args(argv)
    caminho = Path(args.arquivo)

    try:
        if args.comando == "adicionar":
            linha = adicionar_transacao(
                caminho,
                tipo=args.tipo,
                valor=args.valor,
                categoria=args.categoria,
                descricao=args.descricao,
                data=args.data,
            )
            print(f"Registrado: {linha['data']} | {linha['tipo']} | "
                  f"R$ {float(linha['valor']):.2f} | {linha['categoria']}")
        elif args.comando == "listar":
            transacoes = carregar_transacoes(caminho)
            if not transacoes:
                print("Nenhuma transação registrada.")
                return 0
            for t in transacoes:
                print(f"{t['data']} | {t['tipo']:8} | R$ {float(t['valor']):>8.2f} "
                      f"| {t['categoria']} | {t['descricao']}")
        elif args.comando == "resumo":
            transacoes = carregar_transacoes(caminho)
            totais = calcular_totais(transacoes)
            print(f"Receitas: R$ {totais['receitas']:.2f}")
            print(f"Despesas: R$ {totais['despesas']:.2f}")
            print(f"Saldo:    R$ {totais['saldo']:.2f}")
            print()
            if args.por == "categoria":
                for categoria, saldo in resumo_por_categoria(transacoes).items():
                    print(f"{categoria}: R$ {saldo:.2f}")
            else:
                for mes, valores in resumo_por_mes(transacoes).items():
                    print(f"{mes}: receitas R$ {valores['receitas']:.2f} | "
                          f"despesas R$ {valores['despesas']:.2f} | "
                          f"saldo R$ {valores['saldo']:.2f}")
    except ValueError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
