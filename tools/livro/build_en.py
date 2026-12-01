#!/usr/bin/env python3
"""Monta ANTEMANHÃ em LaTeX (pandoc para o corpo, memoir para o livro)."""
import glob, os, re, subprocess, sys

SRC = "/mnt/project"
OUT = "/home/claude/livro"

files = sorted(glob.glob(os.path.join(SRC, "claude_en_ch_*.md")))
# ordem: 27 antes de 27b (sorted já garante "27_" < "27b"? "_"=0x5f, "b"=0x62 -> sim)

def convert(md: str) -> str:
    out = []
    for line in md.splitlines():
        s = line.strip()
        m = re.match(r"^#\s+PART\s+([IVX]+)\s+—\s+(.+)$", s)
        if m:
            out.append(f"\n```{{=latex}}\n\\livropart{{{m.group(1)}}}{{{m.group(2)}}}\n```\n")
            continue
        m = re.match(r"^##\s+(\d+[a-z]?)\.\s+(.+)$", s)
        if m:
            out.append(f"\n```{{=latex}}\n\\livrochapter{{{m.group(1)}}}{{{m.group(2)}}}\n```\n")
            continue
        m = re.match(r"^##\s+(.+)$", s)
        if m:
            out.append(f"\n```{{=latex}}\n\\livrointerlude{{{m.group(1)}}}\n```\n")
            continue
        m = re.match(r"^\*\*(\d+)\.\*\*$", s)
        if m:
            out.append(f"\n```{{=latex}}\n\\secaonum{{{m.group(1)}}}\n```\n")
            continue
        if s == "---":
            out.append("\n```{=latex}\n\\scenebreak\n```\n")
            continue
        out.append(line)
    return "\n".join(out)

parts = []
for f in files:
    name = os.path.basename(f)
    md = open(f, encoding="utf-8").read()
    if name.startswith("claude_en_ch_19_"):
        # Parte III não tem cabeçalho no arquivo do capítulo 19
        md = "# PART III — THE RECORD\n\n" + md
    parts.append(convert(md))

body_md = "\n\n".join(parts)
open(os.path.join(OUT, "corpo_en.md"), "w", encoding="utf-8").write(body_md)

subprocess.run(["pandoc", "corpo_en.md", "-f", "markdown-auto_identifiers-smart-fancy_lists+hard_line_breaks",
                "-t", "latex", "-o", "corpo_en.tex"], cwd=OUT, check=True)

# primeiro bloco após um título/quebra de cena: sem recuo (convenção editorial)
tex = open(os.path.join(OUT, "corpo_en.tex"), encoding="utf-8").read()
tex = re.sub(r"(\\(?:livrochapter|livrointerlude|scenebreak|secaonum)(?:\{[^}]*\})*\s*\n\n)(?!\\)",
             r"\1\\noindent ", tex)
tex = re.sub(r"(\\livrointerlude\{[^}]*\}\s*)\\noindent\s*\\scenebreak\s*", r"\1", tex)
tex = re.sub(r"(\\livrointerlude\{[^}]*\}\s*)\\scenebreak\s*", r"\1", tex)
# travessão nunca no início de linha quando está no meio do parágrafo
tex = re.sub(r"(?<=\S)[ \n]---", "~---", tex)
open(os.path.join(OUT, "corpo_en.tex"), "w", encoding="utf-8").write(tex)
print("ok", len(files), "arquivos")
