"""Testes do controle de gastos."""

import pytest

from controle_gastos import (
    adicionar_transacao,
    calcular_totais,
    carregar_transacoes,
    resumo_por_categoria,
    resumo_por_mes,
    validar_data,
)


def _popular(tmp_path):
    """Cria um CSV de exemplo e devolve seu caminho."""
    caminho = tmp_path / "gastos.csv"
    adicionar_transacao(caminho, "receita", 3000.0, "Salário", data="2026-11-05")
    adicionar_transacao(caminho, "despesa", 120.0, "Alimentação", data="2026-11-06")
    adicionar_transacao(caminho, "despesa", 80.0, "Alimentação", data="2026-11-20")
    adicionar_transacao(caminho, "despesa", 200.0, "Transporte", data="2026-12-02")
    return caminho


def test_adicionar_cria_arquivo_com_cabecalho(tmp_path):
    caminho = _popular(tmp_path)
    transacoes = carregar_transacoes(caminho)
    assert len(transacoes) == 4
    assert transacoes[0]["tipo"] == "receita"
    assert transacoes[0]["valor"] == "3000.00"


def test_carregar_arquivo_inexistente_retorna_lista_vazia(tmp_path):
    assert carregar_transacoes(tmp_path / "nao-existe.csv") == []


def test_calcular_totais(tmp_path):
    totais = calcular_totais(carregar_transacoes(_popular(tmp_path)))
    assert totais == {"receitas": 3000.0, "despesas": 400.0, "saldo": 2600.0}


def test_resumo_por_categoria(tmp_path):
    resumo = resumo_por_categoria(carregar_transacoes(_popular(tmp_path)))
    assert resumo == {"Alimentação": -200.0, "Salário": 3000.0, "Transporte": -200.0}


def test_resumo_por_mes(tmp_path):
    resumo = resumo_por_mes(carregar_transacoes(_popular(tmp_path)))
    assert resumo["2026-11"] == {"receitas": 3000.0, "despesas": 200.0, "saldo": 2800.0}
    assert resumo["2026-12"] == {"receitas": 0.0, "despesas": 200.0, "saldo": -200.0}


def test_tipo_invalido_levanta_erro(tmp_path):
    with pytest.raises(ValueError, match="Tipo inválido"):
        adicionar_transacao(tmp_path / "g.csv", "outro", 10.0, "Teste")


def test_valor_nao_positivo_levanta_erro(tmp_path):
    with pytest.raises(ValueError, match="maior que zero"):
        adicionar_transacao(tmp_path / "g.csv", "despesa", 0, "Teste")


def test_data_invalida_levanta_erro():
    with pytest.raises(ValueError, match="Data inválida"):
        validar_data("06/11/2026")
