"""The resource pack without the pictures in not-public.txt. usage: public.py <pack zip> <new zip>"""
import os, re, sys, zipfile
T = 'assets/minecraft/textures/'
skip = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'not-public.txt')).read().split())
def hidden(n):
    if not n.startswith(T): return False
    n = re.sub(r'\.png(\.mcmeta)?$', '', n[len(T):]); return n in skip or re.sub(r'_[ns]$', '', n) in skip
with zipfile.ZipFile(sys.argv[1]) as a, zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as b:
    left = 0
    for n in a.namelist():
        if hidden(n): left += 1
        else: b.writestr(n, a.read(n))
print('left out', left, 'files')
