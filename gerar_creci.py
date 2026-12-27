"""Gera creci.xml (formato ZAP antigo aceito pelo Portal CRECI) a partir do XML do Grupo SP Imovel da Praedium.

Correcoes:
 - acrescenta <UF> (copiado de <Estado>), exigido pelo CRECI;
 - preenche <CategoriaImovel> vazio com "Padrao";
 - remove numero e complemento do endereco (privacidade); mantem rua, bairro e CEP.
"""
import os, sys, urllib.request, xml.etree.ElementTree as ET

FONTE = "https://assets.praedium.com.br/13166ataSyoeyI8q4jVG/grupo-sp-imovel/anuncios.xml"
SAIDA = "creci.xml"
MINIMO = int(os.environ.get("MINIMO", "20"))
CATEGORIA_PADRAO = "Padrão"


def ler(origem):
    if origem.startswith("http"):
        req = urllib.request.Request(origem, headers={"User-Agent": "creci-xml/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    with open(origem, "rb") as f:
        return f.read()


def filho(el, nome):
    for c in el:
        if c.tag == nome:
            return c
    return None


def main(origem=FONTE):
    raiz = ET.fromstring(ler(origem))
    imoveis = list(raiz.iter("Imovel"))
    if len(imoveis) < MINIMO:
        sys.exit(f"XML de origem com apenas {len(imoveis)} imoveis; creci.xml mantido sem alteracao.")
    sem_cat = 0
    for im in imoveis:
        estado = filho(im, "Estado")
        uf = filho(im, "UF")
        valor_uf = (estado.text or "").strip() if estado is not None else ""
        if uf is None:
            uf = ET.Element("UF")
            pos = list(im).index(estado) + 1 if estado is not None else len(im)
            im.insert(pos, uf)
        if not (uf.text or "").strip():
            uf.text = valor_uf or "MG"
        cat = filho(im, "CategoriaImovel")
        if cat is None:
            cat = ET.SubElement(im, "CategoriaImovel")
        if not (cat.text or "").strip():
            cat.text = CATEGORIA_PADRAO
            sem_cat += 1
        for nome in ("Numero", "Complemento"):
            el = filho(im, nome)
            if el is not None:
                im.remove(el)
    ET.ElementTree(raiz).write(SAIDA, encoding="utf-8", xml_declaration=True)
    print(f"{len(imoveis)} imoveis gravados em {SAIDA}; categoria preenchida em {sem_cat}.")


if __name__ == "__main__":
    main(*sys.argv[1:])
