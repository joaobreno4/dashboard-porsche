"""Embute data/vendas.json no template e gera o index.html (arquivo único)."""
import pathlib
raiz = pathlib.Path(__file__).resolve().parent.parent
html = (raiz / "src/template.html").read_text(encoding="utf-8")
dados = (raiz / "data/vendas.json").read_text(encoding="utf-8")
(raiz / "index.html").write_text(html.replace("/*__DADOS__*/[]", dados), encoding="utf-8")
print("index.html gerado")
