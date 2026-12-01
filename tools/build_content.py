#!/usr/bin/env python3
"""Gera data/pt.json, data/en.json (livro inteiro) e data/*.meta.json (página inicial) a partir de content/.

Uso:  python3 tools/build_content.py

content/pt/livro.json      -> título, autoria, sinopse, capa (português)
content/pt/capitulos/*.md  -> capítulos em português, em ordem alfabética
content/en/book.json       -> o mesmo para a edição em inglês
content/en/chapters/*.md   -> capítulos em inglês

Marcação aceita nos capítulos (a mesma dos arquivos do projeto):
  # PARTE I — Título   /  # PART I — Title   -> abertura de parte
  ## 12. Título                               -> capítulo numerado (aceita 24b)
  ## Título                                   -> interlúdio sem número
  ---                                         -> quebra de cena
  **3.**                                      -> número de seção dentro do capítulo
  *itálico*  **negrito**                      -> ênfase
Linhas seguidas sem linha em branco viram quebras de linha no mesmo parágrafo.
Só texto: nenhum HTML dos arquivos é passado adiante (o site escapa tudo).
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITIONS = [("pt", "livro.json", "capitulos"), ("en", "book.json", "chapters")]

PART = re.compile(r"^#\s+(?:PARTE|PART)\s+([IVXLC]+)\s+[—–-]\s+(.+)$")
CHAP = re.compile(r"^##\s+(\d+[a-z]?)\.\s+(.+)$")
INTER = re.compile(r"^##\s+(.+)$")
SECNUM = re.compile(r"^\*\*(\d+)\.\*\*$")


def parse(md_files):
    sections, cur, para = [], None, []

    def flush():
        nonlocal para
        if para and cur is not None:
            cur["blocks"].append({"k": "p", "x": "\n".join(para)})
        para = []

    for path in md_files:
        for raw in open(path, encoding="utf-8").read().splitlines():
            line = raw.strip()
            m = PART.match(line)
            if m:
                flush()
                sections.append({"type": "part", "num": m.group(1), "title": m.group(2).strip()})
                cur = None
                continue
            m = CHAP.match(line)
            if m:
                flush()
                cur = {"type": "chapter", "num": m.group(1), "title": m.group(2).strip(), "blocks": []}
                sections.append(cur)
                continue
            m = INTER.match(line)
            if m:
                flush()
                cur = {"type": "interlude", "num": "", "title": m.group(1).strip(), "blocks": []}
                sections.append(cur)
                continue
            if cur is None:
                if line:
                    print(f"aviso: texto fora de capítulo em {os.path.basename(path)}: {line[:60]}", file=sys.stderr)
                continue
            if line == "---":
                flush()
                if cur["blocks"]:
                    cur["blocks"].append({"k": "sb"})
                continue
            m = SECNUM.match(line)
            if m:
                flush()
                cur["blocks"].append({"k": "sn", "x": m.group(1)})
                continue
            if not line:
                flush()
                continue
            para.append(line)
        flush()
    # interlúdios não começam com quebra de cena
    for s in sections:
        if s["type"] != "part":
            while s["blocks"] and s["blocks"][0]["k"] == "sb":
                s["blocks"].pop(0)
            s["chars"] = sum(len(b.get("x", "")) for b in s["blocks"])
            s["words"] = sum(len(re.findall(r"[\wÀ-ÿ'’-]+", b.get("x", ""))) for b in s["blocks"])
    return sections


def main():
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    for lang, meta_name, folder in EDITIONS:
        meta = json.load(open(os.path.join(ROOT, "content", lang, meta_name), encoding="utf-8"))
        files = sorted(glob.glob(os.path.join(ROOT, "content", lang, folder, "*.md")))
        if not files:
            print(f"aviso: nenhum capítulo em content/{lang}/{folder}/", file=sys.stderr)
        meta["sections"] = parse(files)
        out = os.path.join(ROOT, "data", f"{lang}.json")
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, separators=(",", ":"))
        # versão leve para a página inicial (sem o texto dos capítulos)
        light = dict(meta, sections=[{k: v for k, v in s.items() if k != "blocks"} for s in meta["sections"]])
        with open(os.path.join(ROOT, "data", f"{lang}.meta.json"), "w", encoding="utf-8") as fh:
            json.dump(light, fh, ensure_ascii=False, separators=(",", ":"))
        n = sum(1 for s in meta["sections"] if s["type"] == "chapter")
        print(f"{lang}: {n} capítulos, {len(meta['sections'])} seções -> data/{lang}.json ({os.path.getsize(out)//1024} KB)")


if __name__ == "__main__":
    main()
