"""Experimento isolado de scraping: Playwright renderiza JS, BS4 analisa DOM.

A versão anterior do projeto utiliza Requests + BeautifulSoup em HTML estático.
Este módulo não altera essa extração e não afirma coleta dinâmica do INCA
sem evidência real. O caso local em HTML é apenas um teste sintético controlado.
"""
from __future__ import annotations
from pathlib import Path
import shutil
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
import requests
from bs4 import BeautifulSoup

URL_INCA = "https://www.gov.br/inca/pt-br/assuntos/cancer/numeros/estimativa"
UA = "KYNOVA-X-AT-prototipo-academico/1.0 (coleta pontual sem automacao massiva)"
EXEMPLO = Path(__file__).resolve().with_name("dinamica_exemplo_at.html")


class FonteBloqueada(ValueError):
    pass


def conferir_url_inca(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "www.gov.br" or not parsed.path.startswith("/inca/"):
        raise FonteBloqueada("Apenas URLs HTTPS do INCA em www.gov.br/inca/ são permitidas.")
    if parsed.username or parsed.password or parsed.port:
        raise FonteBloqueada("A URL fornecida não é permitida.")


def extrair_textos(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    principal = soup.find("main") or soup
    resultado = []
    for tag in principal.find_all(["h1", "h2", "h3", "p"]):
        txt = tag.get_text(" ", strip=True)
        if txt:
            resultado.append({"tipo": tag.name, "texto": txt})
    return resultado[:150]


def verificar_permissao_robots(url: str) -> bool:
    """Falha de forma conservadora quando robots.txt não pode ser lido."""
    conferir_url_inca(url)
    try:
        resp = requests.get("https://www.gov.br/robots.txt", headers={"User-Agent": UA}, timeout=12)
        resp.raise_for_status()
        rp = RobotFileParser()
        rp.parse(resp.text.splitlines())
        return rp.can_fetch(UA, url)
    except requests.RequestException:
        return False


def renderizar_dom(url: str, *, url_de_teste_local: bool = False) -> str:
    if url_de_teste_local:
        if url != EXEMPLO.resolve().as_uri():
            raise FonteBloqueada("Somente o arquivo de teste fornecido é permitido no modo local.")
    else:
        conferir_url_inca(url)
        if not verificar_permissao_robots(url):
            raise FonteBloqueada("A política robots.txt não foi autorizada ou não pôde ser verificada.")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Instale os requisitos opcionais e o Chromium do Playwright.") from exc
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception:
                # Chromium do sistema ajuda em máquinas com navegador instalado,
                # sem dispensar a biblioteca Playwright.
                executavel = (shutil.which("chromium") or shutil.which("chromium-browser")
                               or shutil.which("google-chrome"))
                if not executavel:
                    raise
                browser = p.chromium.launch(headless=True, executable_path=executavel,
                                            args=["--no-sandbox"])
            try:
                page = browser.new_page(user_agent=UA)
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                # Espera limitada para scripts que inserem informações após o DOM inicial.
                page.wait_for_timeout(1200)
                return page.content()
            finally:
                browser.close()
    except Exception as exc:
        raise RuntimeError("Não foi possível renderizar a página no navegador; confira a instalação, a URL e a conexão.") from exc


def executar_teste_local() -> dict:
    """Comprova a técnica em conteúdo fictício, não prova coleta dinâmica de fonte externa."""
    html_estatico = EXEMPLO.read_text(encoding="utf-8")
    com_js = extrair_textos(renderizar_dom(EXEMPLO.resolve().as_uri(), url_de_teste_local=True))
    sem_js = extrair_textos(html_estatico)
    dinamicos = [r for r in com_js if r not in sem_js]
    return {"origem": "Arquivo HTML FICTÍCIO e LOCAL", "sem_js": sem_js,
            "com_js": com_js, "novos_apos_js": dinamicos, "exemplo_tecnico": True}


def executar_coleta_oficial_inca(url: str = URL_INCA) -> dict:
    conferir_url_inca(url)
    if not verificar_permissao_robots(url):
        raise FonteBloqueada("Coleta impedida pela verificação de robots.txt.")
    resposta = requests.get(url, headers={"User-Agent": UA}, timeout=20)
    resposta.raise_for_status()
    sem_js = extrair_textos(resposta.text)
    com_js = extrair_textos(renderizar_dom(url))
    adicionais = [r for r in com_js if r not in sem_js]
    return {"origem": url, "sem_js": sem_js, "com_js": com_js,
            "novos_apos_js": adicionais, "exemplo_tecnico": False}


if __name__ == "__main__":
    import json
    print(json.dumps(executar_teste_local(), ensure_ascii=False, indent=2))
