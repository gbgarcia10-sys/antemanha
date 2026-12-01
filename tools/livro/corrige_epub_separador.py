import re, sys, zipfile, shutil, os
src, dst = sys.argv[1], sys.argv[2]
zin = zipfile.ZipFile(src)
pat = re.compile(r'<p class="sb">\s*<ul>\s*<li>\s*<ul>\s*<li>\s*\*\s*</p>\s*</li>\s*</ul>\s*</li>\s*</ul>', re.S)
n = 0
with zipfile.ZipFile(dst, 'w') as zout:
    for it in zin.infolist():
        data = zin.read(it.filename)
        if it.filename.endswith('.xhtml'):
            t = data.decode('utf-8'); t, k = pat.subn('<p class="sb">* * *</p>', t); n += k
            # any leftover sb blocks?
            if '<p class="sb">\n<ul>' in t: print('LEFTOVER', it.filename)
            data = t.encode('utf-8')
        comp = zipfile.ZIP_STORED if it.filename == 'mimetype' else zipfile.ZIP_DEFLATED
        zout.writestr(it, data, compress_type=comp)
print(dst, 'fixed', n)
