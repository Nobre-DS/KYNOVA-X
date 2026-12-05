"""Indicadores exploratórios e validação de upload da KYNOVA-X.

Os cálculos avaliam somente a amostra acadêmica do INCA. Não inferem
cobertura assistencial, incidência populacional, impacto ESG ou demanda futura.
"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
import re

import pandas as pd

COLUNAS = ("sexo", "localizacao", "casos", "ano")
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_UPLOAD_LINHAS = 10_000
SEXOS_VALIDOS = {"Homens", "Mulheres"}


class DadosInvalidos(ValueError):
    """Erro que pode ser apresentado ao usuário sem expor uma exceção interna."""


def validar_tabela(dados: pd.DataFrame, *, permitir_vazio: bool = False) -> pd.DataFrame:
    """Valida esquema, preenchimento, valores numéricos e registros duplicados."""
    if not isinstance(dados, pd.DataFrame):
        raise DadosInvalidos("O conteúdo não é uma tabela de dados.")
    faltantes = sorted(set(COLUNAS) - set(dados.columns))
    if faltantes:
        raise DadosInvalidos("Colunas obrigatórias ausentes: " + ", ".join(faltantes))
    if len(dados) > MAX_UPLOAD_LINHAS:
        raise DadosInvalidos(f"O arquivo ultrapassa {MAX_UPLOAD_LINHAS:,} registros.")
    if dados.empty and not permitir_vazio:
        raise DadosInvalidos("O arquivo está vazio.")
    result = dados.loc[:, list(COLUNAS)].copy()
    for c in ("sexo", "localizacao"):
        result[c] = result[c].astype("string").str.strip()
        if result[c].isna().any() or result[c].eq("").any():
            raise DadosInvalidos(f"Há valores ausentes na coluna '{c}'.")
    if not result["sexo"].isin(SEXOS_VALIDOS).all():
        raise DadosInvalidos("A coluna sexo admite somente 'Homens' ou 'Mulheres'.")
    for c in ("casos", "ano"):
        original = result[c].astype("string").str.strip()
        numeros = pd.to_numeric(original, errors="coerce")
        if numeros.isna().any() or (numeros % 1 != 0).any():
            raise DadosInvalidos(f"A coluna '{c}' exige números inteiros válidos.")
        result[c] = numeros.astype("int64")
    if (result["casos"] < 0).any():
        raise DadosInvalidos("A quantidade de casos não pode ser negativa.")
    if (~result["ano"].between(1990, 2100)).any():
        raise DadosInvalidos("O ano deve estar entre 1990 e 2100.")
    if result.duplicated(list(COLUNAS)).any():
        raise DadosInvalidos("Há registros inteiramente duplicados no CSV enviado.")
    return result.reset_index(drop=True)


def ler_upload_csv(conteudo: bytes) -> pd.DataFrame:
    if not isinstance(conteudo, bytes) or not conteudo:
        raise DadosInvalidos("Arquivo CSV não recebido ou vazio.")
    if len(conteudo) > MAX_UPLOAD_BYTES:
        raise DadosInvalidos("O CSV excede o limite de 2 MB.")
    try:
        tabela = pd.read_csv(BytesIO(conteudo), encoding="utf-8-sig", dtype="string")
    except (pd.errors.ParserError, UnicodeError, ValueError, OSError) as exc:
        raise DadosInvalidos("Não foi possível ler o CSV em UTF-8. Confira formato e separador.") from exc
    return validar_tabela(tabela)


def qualidade_da_amostra(dados: pd.DataFrame) -> dict:
    """Mede a qualidade das colunas obrigatórias sem inventar indicadores de saúde."""
    if not isinstance(dados, pd.DataFrame):
        raise DadosInvalidos("Formato inválido para avaliação.")
    presentes = [c for c in COLUNAS if c in dados.columns]
    if len(presentes) != len(COLUNAS):
        return {"linhas": len(dados), "linhas_completas": 0, "completude_pct": 0.0,
                "duplicatas": 0, "colunas_presentes": len(presentes)}
    if dados.empty:
        return {"linhas": 0, "linhas_completas": 0, "completude_pct": 0.0,
                "duplicatas": 0, "colunas_presentes": len(presentes)}
    v = dados[list(COLUNAS)].copy()
    sem_vazios = v.notna().all(axis=1)
    for c in ("sexo", "localizacao"):
        sem_vazios &= v[c].astype("string").str.strip().ne("").fillna(False)
    completas = int(sem_vazios.sum())
    return {"linhas": len(v), "linhas_completas": completas,
            "completude_pct": round(100 * completas / len(v), 2),
            "duplicatas": int(v.duplicated().sum()), "colunas_presentes": len(presentes)}


def resumo_amostral(dados: pd.DataFrame) -> pd.DataFrame:
    """Agrupa APENAS os registros selecionados, sem interpretar total como incidência nacional."""
    v = validar_tabela(dados)
    return (v.groupby(["sexo", "localizacao", "ano"], as_index=False, sort=True)
            .agg(casos=("casos", "sum")))


def frequencia_termos(textos: pd.DataFrame, limite: int = 15) -> pd.DataFrame:
    """Contagem descritiva de palavras dos textos coletados; não é uma métrica clínica."""
    if "texto" not in textos.columns:
        return pd.DataFrame(columns=["termo", "frequencia"])
    ignorar = {"para", "como", "desde", "sobre", "pelos", "pelas", "entre", "mais", "também",
               "com", "dos", "das", "uma", "que", "por", "tem", "são", "ser", "seus", "suas",
               "2026", "2028", "câncer", "inca"}
    contagem: dict[str, int] = {}
    for texto in textos["texto"].dropna().astype(str):
        for palavra in re.findall(r"[a-zà-ÿ]{4,}", texto.casefold()):
            if palavra not in ignorar:
                contagem[palavra] = contagem.get(palavra, 0) + 1
    return pd.DataFrame(sorted(contagem.items(), key=lambda kv: (-kv[1], kv[0]))[:limite],
                        columns=["termo", "frequencia"])


def csv_seguro(df: pd.DataFrame) -> bytes:
    """Neutraliza fórmulas em campos de texto antes de exportar CSV ao usuário."""
    v = df.copy()
    for col in v.select_dtypes(include=["object", "string"]).columns:
        v[col] = v[col].map(lambda x: "'" + x if isinstance(x, str)
                           and x.lstrip().startswith(("=", "+", "-", "@")) else x)
    return v.to_csv(index=False).encode("utf-8-sig")
