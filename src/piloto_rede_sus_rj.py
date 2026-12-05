"""Valida e analisa indicadores oficiais padronizados do piloto SUS RJ.

Módulo independente. Não lê nem altera arquivos dos cinco TPs.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pandas as pd

COLUNAS_ACESSO = ["ano", "uf", "localizacao", "faixa_tempo", "casos", "criterio_territorial"]
COLUNAS_CNES = ["competencia", "uf", "cnes", "servico_codigo", "servico_descricao", "atendimento_sus"]
FAIXAS = ("Até 30 dias", "31 a 60 dias", "Mais de 60 dias", "Sem informação")
PERIODOS = (2026, 2027, 2028)
FONTE_INCA = "https://www.gov.br/inca/pt-br/assuntos/cancer/numeros/estimativa/estado-capital/rio-de-janeiro/rio-de-janeiro"


def _obrigatorias(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    ausentes = sorted(set(colunas) - set(df.columns))
    if ausentes:
        raise ValueError("Colunas obrigatórias ausentes: " + ", ".join(ausentes))
    return df.loc[:, colunas].copy()


def importar_csv(arquivo: Any) -> pd.DataFrame:
    """Importa arquivo CSV UTF-8 com delimitador detectado, sem supor sua origem."""
    try:
        df = pd.read_csv(arquivo, sep=None, engine="python", dtype=str, encoding="utf-8-sig")
    except (ValueError, UnicodeDecodeError, pd.errors.ParserError, OSError) as exc:
        raise ValueError("Não foi possível ler o CSV. Utilize codificação UTF-8.") from exc
    df.columns = [str(c).strip() for c in df.columns]
    return df


def validar_acesso(df: pd.DataFrame) -> pd.DataFrame:
    """Recebe recorte agregado do PAINEL-Oncologia, previamente padronizado.

    Faixas devem ser mutuamente exclusivas; dados de residência e local de
    tratamento não podem ser combinados no mesmo cálculo.
    """
    d = _obrigatorias(df, COLUNAS_ACESSO)
    for col in ("uf", "localizacao", "faixa_tempo", "criterio_territorial"):
        d[col] = d[col].astype("string").str.strip()
    d["ano"] = pd.to_numeric(d["ano"], errors="coerce")
    d["casos"] = pd.to_numeric(d["casos"], errors="coerce")
    if d.empty:
        raise ValueError("O arquivo de acesso está vazio.")
    if d[["ano", "casos"]].isna().any().any():
        raise ValueError("Ano ou quantidade de casos inválidos.")
    if not (d["ano"] % 1 == 0).all() or not (d["casos"] % 1 == 0).all():
        raise ValueError("Ano e quantidade de casos devem ser números inteiros.")
    if (d["casos"] < 0).any():
        raise ValueError("A quantidade de casos não pode ser negativa.")
    if not d["uf"].eq("RJ").all() or not d["localizacao"].eq("Mama feminina").all():
        raise ValueError("Utilize apenas o recorte RJ, Mama feminina, neste piloto.")
    if not d["faixa_tempo"].isin(FAIXAS).all():
        raise ValueError("Faixa de tempo inválida. Consulte o modelo de importação.")
    if not d["criterio_territorial"].isin(("residencia", "tratamento")).all():
        raise ValueError("Critério territorial deve ser residencia ou tratamento.")
    if d["criterio_territorial"].nunique() != 1:
        raise ValueError("Não misture residência e local de tratamento na mesma análise.")
    if d.duplicated(["ano", "uf", "localizacao", "faixa_tempo", "criterio_territorial"]).any():
        raise ValueError("Existem linhas duplicadas para ano, faixa e critério territorial.")
    d["ano"] = d["ano"].astype(int)
    d["casos"] = d["casos"].astype(int)
    return d


def calcular_acesso(df: pd.DataFrame, ano: int) -> dict[str, int | float | str | None]:
    d = validar_acesso(df)
    d = d[d["ano"] == int(ano)]
    if d.empty:
        raise ValueError("Não há registros de acesso para o período selecionado.")
    somas = d.groupby("faixa_tempo")["casos"].sum().to_dict()
    em_ate_60 = somas.get("Até 30 dias", 0) + somas.get("31 a 60 dias", 0)
    apos_60 = somas.get("Mais de 60 dias", 0)
    sem_info = somas.get("Sem informação", 0)
    tratados = em_ate_60 + apos_60
    return {
        "ano": int(ano),
        "criterio_territorial": d["criterio_territorial"].iloc[0],
        "tratados_com_tempo_conhecido": int(tratados),
        "ate_60_dias": int(em_ate_60),
        "apos_60_dias": int(apos_60),
        "sem_informacao": int(sem_info),
        "percentual_ate_60": round(100 * em_ate_60 / tratados, 2) if tratados else None,
    }


def validar_cnes(df: pd.DataFrame) -> pd.DataFrame:
    """Aceita extração CNES já padronizada e declarada, sem inferir capacidade."""
    d = _obrigatorias(df, COLUNAS_CNES)
    for c in COLUNAS_CNES:
        d[c] = d[c].astype("string").str.strip()
    if d.empty:
        raise ValueError("O arquivo do CNES está vazio.")
    if not d["uf"].eq("RJ").all():
        raise ValueError("O piloto aceita apenas estabelecimentos do RJ.")
    if not d["competencia"].str.fullmatch(r"\d{6}").fillna(False).all():
        raise ValueError("A competência deve estar no formato AAAAMM.")
    if not d["competencia"].str[4:6].isin([f"{i:02d}" for i in range(1, 13)]).all():
        raise ValueError("Mês inválido na competência.")
    if not d["servico_codigo"].eq("132").all():
        raise ValueError("Este piloto considera apenas o serviço especializado 132, Oncologia.")
    if not d["atendimento_sus"].isin(("Sim", "Não", "Não informado")).all():
        raise ValueError("Atendimento SUS deve ser Sim, Não ou Não informado.")
    if not d["cnes"].str.fullmatch(r"\d{7}").fillna(False).all():
        raise ValueError("O código CNES deve conter sete dígitos, inclusive zeros à esquerda.")
    return d


def contar_estabelecimentos(df: pd.DataFrame, competencia: str) -> dict[str, int | str]:
    d = validar_cnes(df)
    d = d[d["competencia"] == competencia]
    if d.empty:
        raise ValueError("Não há registros CNES para a competência selecionada.")
    return {
        "competencia": competencia,
        "estabelecimentos_com_servico_132": int(d["cnes"].nunique()),
        "estabelecimentos_com_sus_declarado": int(d.loc[d["atendimento_sus"].eq("Sim"), "cnes"].nunique()),
    }


def linha_base_inca(caminho: str | Path) -> dict[str, Any]:
    d = pd.read_csv(caminho, sep=";", dtype={"uf": str})
    if len(d) != 1:
        raise ValueError("A referência do INCA deve conter exatamente um registro validado.")
    r = d.iloc[0]
    if r["uf"] != "RJ" or r["localizacao"] != "Mama feminina" or int(r["casos_estimados_por_ano"]) != 10360:
        raise ValueError("A referência do INCA diverge do valor oficial verificado.")
    return r.to_dict()
