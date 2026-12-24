"""The armor of our mod as it is worn. usage: suit.py <client jar> <blocks zip> <models.tsv> <folder with our pictures> <out folder>"""
import importlib, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skins, faces
J, P, M, SRC, OUT = sys.argv[1:]; importlib.import_module('skin_things'); skins.load(M); faces.jar = zipfile.ZipFile(J); faces.pack = zipfile.ZipFile(P)
class Ours:
    def read(self, n): return open(SRC + '/textures/entity/' + n[len(skins.E):], 'rb').read()
for k in ('humanoid', 'humanoid_leggings'):
    n = f'equipment/{k}/power_suit'; f = f'{OUT}/assets/bmm/textures/entity/{n}.png'; os.makedirs(os.path.dirname(f), exist_ok=True); im = skins.finish(skins.paint(n, Ours())); im.save(f); print(f[-60:], im.size)
