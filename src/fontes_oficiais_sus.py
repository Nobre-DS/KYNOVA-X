"""Consultas e validações de bases oficiais do SUS.

Extensão independente da KYNOVA-X. Não modifica as rotas da API ou os cinco TPs.
Nunca considera estimativas de incidência como atendimentos registrados.
"""
from __future__ import annotations

import io
import re
import csv
import zipfile
import unicodedata
from typing import Any

import pandas as pd
import requests

API_IBGE = "https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/-1/variaveis/9324"
API_CNES = "https://apidadosabertos.saude.gov.br/cnes/estabelecimentos"
ARQUIVO_CNES_2026 = (
    "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/saes/drac/"
    "CNES_Servico_Espec/csv/cnes_servicos_espec_cadastrados_2026_csv.zip"
)
PORTAL_CNES = "https://dadosabertos.saude.gov.br/dataset/cnes_servicos_especializados"
PORTAL_CNES_ESTABELECIMENTOS = "https://cnes.datasus.gov.br/pages/estabelecimentos/consulta.jsp"
PORTAL_PAINEL = "https://tabnet.datasus.gov.br/cgi/dhdat.exe?PAINEL_ONCO/PAINEL_ONCOLOGIABR.def"
PORTAL_PRODUCAO = "https://datasus.saude.gov.br/informacoes-de-saude-tabnet/"

UF_CODIGO = {
    "AC": 12, "AL": 27, "AP": 16, "AM": 13, "BA": 29, "CE": 23,
    "DF": 53, "ES": 32, "GO": 52, "MA": 21, "MT": 51, "MS": 50,
    "MG": 31, "PA": 15, "PB": 25, "PR": 41, "PE": 26, "PI": 22,
    "RJ": 33, "RN": 24, "RS": 43, "RO": 11, "RR": 14, "SC": 42,
    "SP": 35, "SE": 28, "TO": 17,
}

class FalhaFonte(ValueError):
    """Falha de consulta, formato ou validação de uma fonte externa."""


def _baixar_json(url: str, params: dict[str, Any], sessao=None):
    requisitante = sessao if sessao is not None else requests
    try:
        resposta = requisitante.get(url, params=params, timeout=(8, 22),
                                   headers={"User-Agent": "KYNOVA-X-projeto-academico/1.0"})
        resposta.raise_for_status()
        return resposta.json()
    except (requests.RequestException, ValueError) as exc:
        raise FalhaFonte("A fonte oficial não respondeu com dados válidos. "
                         "Verifique a conexão e tente novamente.") from exc


def analisar_populacao_ibge(payload: Any, uf: str) -> pd.DataFrame:
    """Extrai a série publicada pela API de Agregados do IBGE (tabela 6579)."""
    if not isinstance(payload, list) or not payload:
        raise FalhaFonte("A resposta do IBGE está vazia.")
    linhas = []
    for item in payload:
        for resultado in item.get("resultados", []):
            for serie in resultado.get("series", []):
                local = serie.get("localidade", {})
                # Exige que a API identifique a UF selecionada.
                if str(local.get("id")) != str(UF_CODIGO[uf]):
                    continue
                for ano, valor in serie.get("serie", {}).items():
                    numero = str(valor).strip().replace(".", "")
                    if re.fullmatch(r"\d{4}", str(ano)) and numero.isdecimal():
                        linhas.append({"Ano": int(ano), "UF": uf,
                                       "População residente estimada": int(numero)})
    if not linhas:
        raise FalhaFonte("O IBGE não retornou estimativas de população para o recorte.")
    return pd.DataFrame(linhas).drop_duplicates(["Ano", "UF"]).sort_values("Ano").reset_index(drop=True)


def consultar_ibge(uf: str, sessao=None) -> pd.DataFrame:
    if uf not in UF_CODIGO:
        raise FalhaFonte("UF inválida.")
    retorno = _baixar_json(API_IBGE, {"localidades": f"N3[{UF_CODIGO[uf]}]"}, sessao)
    return analisar_populacao_ibge(retorno, uf)


def extrair_cnes_api(payload: Any) -> pd.DataFrame:
    """Converte resposta paginada da API DEMAS sem afirmar cobertura total."""
    if isinstance(payload, dict):
        for chave in ("estabelecimentos", "dados", "items", "resultados", "data"):
            if isinstance(payload.get(chave), list):
                payload = payload[chave]
                break
    if not isinstance(payload, list):
        raise FalhaFonte("Resposta do CNES sem lista de estabelecimentos reconhecível.")
    linhas = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        linhas.append({
            "CNES": str(item.get("codigo_cnes", item.get("cnes", ""))).strip(),
            "Estabelecimento": str(item.get("nome_fantasia", item.get("nome_estabelecimento", "Não informado"))),
            "Município": str(item.get("municipio", item.get("nome_municipio", "Não informado"))),
            "Tipo": str(item.get("descricao_tipo_unidade", item.get("tipo_unidade", "Não informado"))),
        })
    return pd.DataFrame(linhas, columns=["CNES", "Estabelecimento", "Município", "Tipo"])


def consultar_cnes_api(uf: str, limite: int = 20, sessao=None) -> pd.DataFrame:
    if uf not in UF_CODIGO or not 1 <= limite <= 20:
        raise FalhaFonte("UF ou limite inválido.")
    payload = _baixar_json(API_CNES, {"codigo_uf": UF_CODIGO[uf],
                                            "status": 1, "limit": limite, "offset": 0}, sessao)
    return extrair_cnes_api(payload)


def _norm_col(nome: str) -> str:
    normal = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", normal.lower()).strip("_")


def _arquivo_aberto(conteudo: bytes, *, max_mb: int = 100):
    if len(conteudo) > max_mb * 1024 * 1024:
        raise FalhaFonte(f"Arquivo acima do limite de {max_mb} MB.")
    if zipfile.is_zipfile(io.BytesIO(conteudo)):
        z = zipfile.ZipFile(io.BytesIO(conteudo))
        arquivos = [x for x in z.infolist() if x.filename.lower().endswith(".csv")
                    and not x.is_dir() and not x.filename.startswith("__MACOSX")]
        if not arquivos:
            z.close()
            raise FalhaFonte("O ZIP não contém um arquivo CSV.")
        arquivos.sort(key=lambda x: x.file_size, reverse=True)
        escolhido = arquivos[0]
        if escolhido.file_size > 400 * 1024 * 1024:
            z.close()
            raise FalhaFonte("CSV descompactado acima do limite de segurança de 400 MB.")
        stream = z.open(escolhido)
        return z, stream
    return None, io.BytesIO(conteudo)


def _ler_chunks(conteudo: bytes, nomes_necessarios: set[str], tamanho_bloco=50000):
    z, arq = _arquivo_aberto(conteudo)
    try:
        amostra = arq.read(65536)
        try:
            texto_amostra = amostra.decode("utf-8-sig")
            codificacao = "utf-8-sig"
        except UnicodeDecodeError:
            texto_amostra = amostra.decode("latin-1")
            codificacao = "latin-1"
        texto = texto_amostra.splitlines()[0] if texto_amostra else ""
        try:
            separador = csv.Sniffer().sniff(texto, delimiters=",;\t|").delimiter
        except csv.Error:
            separador = ";" if texto.count(";") >= texto.count(",") else ","
        arq.seek(0)
        try:
            leitor = pd.read_csv(arq, sep=separador, dtype=str, encoding=codificacao,
                                usecols=lambda c: _norm_col(c) in nomes_necessarios,
                                chunksize=tamanho_bloco, on_bad_lines="skip", low_memory=False)
            for d in leitor:
                d.columns = [_norm_col(c) for c in d.columns]
                yield d
        except (UnicodeDecodeError, pd.errors.ParserError) as exc:
            raise FalhaFonte("Não foi possível interpretar o CSV oficial. Verifique a codificação.") from exc
    finally:
        arq.close()
        if z is not None:
            z.close()


def extrair_servicos_oncologicos_cnes(conteudo: bytes, uf: str = "RJ") -> pd.DataFrame:
    """Lê CSV/ZIP oficial 'Relação dos Serviços Especializados' e filtra 132.

    Só considera 'SUS' quando o próprio registro declara atendimento SUS.
    """
    if uf not in UF_CODIGO:
        raise FalhaFonte("UF inválida.")
    colunas = {"competencia", "uf", "ibge", "municipio", "cnes", "nome_fantasia",
               "servico", "serv_amb_sus", "serv_hosp_sus"}
    resultado = []
    encontrados_campos = False
    for parte in _ler_chunks(conteudo, colunas):
        faltantes = {"uf", "cnes", "servico", "competencia"} - set(parte.columns)
        if faltantes:
            raise FalhaFonte("O arquivo do CNES não contém as colunas obrigatórias: " + ", ".join(sorted(faltantes)))
        encontrados_campos = True
        marcado = parte["uf"].astype(str).str.strip().str.upper().eq(uf)
        oncologia = parte["servico"].astype(str).str.match(r"^\s*0*132\b", na=False)
        subset = parte.loc[marcado & oncologia].copy()
        if subset.empty:
            continue
        if "serv_amb_sus" not in subset:
            subset["serv_amb_sus"] = "Não informado"
        if "serv_hosp_sus" not in subset:
            subset["serv_hosp_sus"] = "Não informado"
        for coluna in ("municipio", "nome_fantasia"):
            if coluna not in subset:
                subset[coluna] = "Não informado"
        subset["cnes"] = subset["cnes"].fillna("").str.replace(r"\.0$", "", regex=True).str.zfill(7)
        subset["competencia"] = subset["competencia"].astype(str).str.replace(r"\D", "", regex=True)
        subset["atende_sus"] = (
            subset["serv_amb_sus"].astype(str).str.strip().str.upper().eq("SIM")
            | subset["serv_hosp_sus"].astype(str).str.strip().str.upper().eq("SIM")
        )
        resultado.append(subset[["competencia", "uf", "municipio", "cnes", "nome_fantasia", "atende_sus"]])
    if not encontrados_campos:
        raise FalhaFonte("O arquivo CNES está vazio.")
    if not resultado:
        return pd.DataFrame(columns=["competencia", "uf", "municipio", "cnes", "nome_fantasia", "atende_sus"])
    d = pd.concat(resultado, ignore_index=True).drop_duplicates()
    d = d[d["competencia"].str.fullmatch(r"\d{6}")]
    return d.reset_index(drop=True)


def baixar_cnes_oficial(sessao=None, max_mb: int = 85) -> bytes:
    requisitante = sessao if sessao is not None else requests
    try:
        with requisitante.get(ARQUIVO_CNES_2026, stream=True, timeout=(10, 45)) as resposta:
            resposta.raise_for_status()
            tamanho_declarado = int(resposta.headers.get("Content-Length", "0") or "0")
            if tamanho_declarado > max_mb * 1024 * 1024:
                raise FalhaFonte("A base oficial é grande para uma consulta direta. Baixe o ZIP no portal e importe-o.")
            dados = io.BytesIO()
            for bloco in resposta.iter_content(chunk_size=1024 * 1024):
                dados.write(bloco)
                if dados.tell() > max_mb * 1024 * 1024:
                    raise FalhaFonte("O download ultrapassou o limite de 85 MB. Use a importação manual.")
            return dados.getvalue()
    except requests.RequestException as exc:
        raise FalhaFonte("Não foi possível baixar a base CNES. Utilize o arquivo oficial no campo de importação.") from exc


def validar_producao_sus(conteudo: bytes) -> pd.DataFrame:
    """Importa exportação agregada SIA/SIH padronizada, sem inferir contagem de pacientes."""
    colunas = {"ano", "uf", "sistema", "procedimento", "quantidade"}
    blocos = []
    for bloco in _ler_chunks(conteudo, colunas):
        if not colunas.issubset(bloco.columns):
            raise FalhaFonte("CSV de produção: requer ano, uf, sistema, procedimento e quantidade.")
        bloco = bloco[list(colunas)].copy()
        bloco["ano"] = pd.to_numeric(bloco["ano"], errors="coerce")
        bloco["quantidade"] = pd.to_numeric(bloco["quantidade"], errors="coerce")
        if bloco[["ano", "quantidade"]].isna().any().any() or (bloco["quantidade"] < 0).any():
            raise FalhaFonte("Produção: existem períodos ou quantidades inválidas.")
        if not bloco["sistema"].isin(["SIA/SUS", "SIH/SUS"]).all():
            raise FalhaFonte("Sistema deve ser SIA/SUS ou SIH/SUS.")
        if not bloco["ano"].between(2000, 2100).all():
            raise FalhaFonte("Ano fora do intervalo permitido.")
        blocos.append(bloco)
    if not blocos:
        raise FalhaFonte("Não há registros de produção no arquivo.")
    return pd.concat(blocos, ignore_index=True)
