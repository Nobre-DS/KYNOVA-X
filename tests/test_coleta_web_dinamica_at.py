from pathlib import Path
import sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.coleta_web_dinamica_at import (
    FonteBloqueada, conferir_url_inca, extrair_textos, EXEMPLO, executar_teste_local,
)


def test_restringe_site_a_inca():
    conferir_url_inca("https://www.gov.br/inca/pt-br/assuntos/cancer/numeros/estimativa")
    for url in ["http://www.gov.br/inca/", "https://evil.com/inca/", "file:///etc/passwd",
                "https://www.gov.br:9000/inca/", "https://www.gov.br/saude/"]:
        with pytest.raises(FonteBloqueada):
            conferir_url_inca(url)


def test_bs4_nao_ve_conteudo_criado_por_javascript_sem_browser():
    texto = extrair_textos(EXEMPLO.read_text(encoding="utf-8"))
    assert not any("parágrafo fictício foi inserido" in item["texto"] for item in texto)


def test_extracao_html_sem_scripts():
    r = extrair_textos("<main><h1>Título</h1><p>Um parágrafo</p></main><p>fora do main</p>")
    assert len(r) == 2 and r[1]["texto"] == "Um parágrafo"


def test_renderizacao_js_se_chromium_disponivel():
    try:
        r = executar_teste_local()
    except RuntimeError:
        pytest.skip("Chromium não instalado neste ambiente (requisito opcional do ensaio)")
    assert r["exemplo_tecnico"]
    assert any("parágrafo fictício foi inserido" in item["texto"] for item in r["novos_apos_js"])
