"""Gera sitemap-imoveis.xml a partir do feed VRSync da Praedium (conexao "Sitemap Google")."""
import sys, urllib.request, xml.etree.ElementTree as ET
from urllib.parse import urlsplit, urlunsplit
from datetime import datetime, timezone

FEED = "https://assets.praedium.com.br/13166ataSyoeyI8q4jVG/central-de-conexoes/3c269bc3-5053-4623-b58c-076ef8c36066-vrsync.xml"
HOST = "eliezermaiconcorretor.com.br"
SAIDA = "sitemap-imoveis.xml"
MINIMO = int(__import__("os").environ.get("MINIMO","20"))  # protecao: se o feed vier quase vazio, nao sobrescreve o sitemap

def local(tag):
    return tag.rsplit('}', 1)[-1]

def limpa(url):
    p = urlsplit(url.strip())
    if p.netloc.lower().replace('www.', '') != HOST or not p.path.startswith('/imovel/'):
        return None
    return urlunsplit(('https', HOST, p.path, '', ''))  # sem parametros (UTM etc.)

def ler_feed(origem):
    if origem.startswith('http'):
        req = urllib.request.Request(origem, headers={'User-Agent': 'sitemap-imoveis/1.0'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    with open(origem, 'rb') as f:
        return f.read()

def main(origem=FEED):
    raiz = ET.fromstring(ler_feed(origem))
    itens = {}
    for listing in raiz.iter():
        if local(listing.tag) != 'Listing':
            continue
        url = data = None
        for el in listing.iter():
            n = local(el.tag)
            if n == 'DetailViewUrl' and el.text:
                url = limpa(el.text)
            elif n in ('ListDate', 'UpdatedDate', 'LastUpdateDate') and el.text and not data:
                data = el.text.strip()[:10]
        if url:
            itens[url] = data
    if len(itens) < MINIMO:
        sys.exit(f"Feed com apenas {len(itens)} anuncios validos; sitemap mantido sem alteracao.")
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in sorted(itens):
        linhas.append('  <url><loc>%s</loc>%s</url>' % (url, f'<lastmod>{itens[url]}</lastmod>' if itens[url] else ''))
    linhas.append('</urlset>')
    with open(SAIDA, 'w', encoding='utf-8') as f:
        f.write('\n'.join(linhas) + '\n')
    print(f"{len(itens)} anuncios gravados em {SAIDA} ({datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC)")

if __name__ == '__main__':
    main(*sys.argv[1:])
