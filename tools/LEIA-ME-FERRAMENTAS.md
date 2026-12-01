# Ferramentas fora do site

Estes arquivos não fazem parte do site publicado. Servem para refazer os PDFs, consertar ePubs e gerar vídeos de divulgação.

## tools/livro — PDF do livro (14×21 cm)
- `build.py` (português) e `build_en.py` (inglês) montam o PDF com XeLaTeX, classe memoir e fonte Crimson Text, a partir do texto do livro em Markdown (pandoc).
- Foram escritos para rodar em `/home/claude/livro` (variável `OUT`). Numa máquina nova, copie esta pasta para lá ou ajuste `OUT`.
- A hifenização em português usa um formato próprio, `xelatexpt.fmt`, gerado a partir de `hyph-pt-gerado.tex` (o TeX instalado não tinha os padrões do português).
- Capas: `capa-pt.jpg` e `capa-en.jpg` (1792×2400).
- Versões já entregues: PT v4 (30-11-2026) e EN v1 (30-11-2026).

## tools/livro/corrige_epub_separador.py
O ePub gerado pelo pandoc transformava o separador de cena "* * *" numa lista malformada, e a Kobo recusava o arquivo. Uso:
`python3 corrige_epub_separador.py entrada.epub saida.epub`
Os ePubs em `baixar/` já estão corrigidos (01-12-2026).

## tools/video — vídeos verticais para TikTok e Reels (1080×1920, 30 fps)
- `video_simples_pao.py`: vídeo 1, texto animado sobre a capa desfocada (16 s).
- `video_animado_pao.py`: vídeo 2, animação com cenas ilustradas e legendas palavra por palavra (55 s). As falas ficam em `TEXTS`; os tempos das legendas e a duração das cenas saem automaticamente das falas.
- Precisam de Python com Pillow e de ffmpeg. Leem a capa em `/home/claude/livro/capa.jpg`.
- Ainda não têm voz: no ambiente onde foram feitos não havia programa de voz nem internet. Com internet liberada, dá para gerar a narração com voz de IA, por exemplo com edge-tts e a voz pt-BR-FranciscaNeural, e juntar ao vídeo com ffmpeg.
