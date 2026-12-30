#!/usr/bin/env python3
"""Confere a versão dentro de um .aab e mostra o versionName. Sai com erro se for diferente da esperada.

Uso: python3 tools/conferir_aab.py ARQUIVO.aab ID_DO_APP
O esperado vem de mr.config.json e de GITHUB_RUN_NUMBER, como em app/build.gradle.
"""
import json
import os
import sys
import zipfile
from pathlib import Path


def campos(b):
    """Lê uma mensagem protobuf: pares (número do campo, valor)."""
    i = 0

    def varint():
        nonlocal i
        n = desloca = 0
        while True:
            c = b[i]
            i += 1
            n |= (c & 127) << desloca
            if c < 128:
                return n
            desloca += 7

    while i < len(b):
        chave = varint()
        tipo = chave & 7
        if tipo == 0:
            valor = varint()
        else:
            tam = {1: 8, 5: 4}.get(tipo) or (varint() if tipo == 2 else sys.exit("::error::Manifesto do .aab em formato desconhecido."))
            valor = b[i:i + tam]
            i += tam
        yield chave >> 3, valor


def versao(aab):
    """versionName e versionCode do manifesto, que no .aab é um XmlNode do aapt2 (Resources.proto)."""
    with zipfile.ZipFile(aab) as z:
        no = z.read("base/manifest/AndroidManifest.xml")
    raiz = next(v for n, v in campos(no) if n == 1)  # XmlNode.element
    attrs = {}
    for n, v in campos(raiz):
        if n == 4:  # XmlElement.attribute: 2 = nome, 3 = valor
            a = dict(campos(v))
            attrs[a.get(2, b"").decode()] = a.get(3, b"").decode()
    return attrs.get("versionName"), attrs.get("versionCode")


def main():
    aab, app = sys.argv[1:]
    cfg = json.loads((Path(__file__).resolve().parent.parent / "mr.config.json").read_text(encoding="utf-8"))
    prod = next(p for p in cfg["products"] if p["id"] == app)
    esperado = (prod.get("versionName", cfg["versionName"]),
                str(cfg["baseVersionCode"] + int(os.environ.get("GITHUB_RUN_NUMBER") or 0)))
    achado = versao(aab)
    if achado != esperado:
        sys.exit(f"::error::{app}: o .aab tem a versão {achado[0]} (código {achado[1]}), mas a esperada é {esperado[0]} (código {esperado[1]}).")
    print(achado[0])


if __name__ == "__main__":
    main()
