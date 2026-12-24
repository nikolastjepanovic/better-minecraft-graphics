"""A small path tracer on the graphics card. Every thing is a real body made of real matter, lit in a photo studio.

A thing is GLSL: `float map(vec3 p)` sets `ID` to the matter of the nearest part. The picture shows x and y from -1 to 1, z points to the viewer.
"""
import os
import moderngl, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = open(HERE + '/lib.glsl', encoding='utf8').read(); TRACE = open(HERE + '/trace.glsl', encoding='utf8').read()
QUAD = '#version 430\nout vec2 uv; void main(){ vec2 p=vec2(gl_VertexID%2*4-1,gl_VertexID/2*4-1); uv=p; gl_Position=vec4(p,0,1); }'
ctx = None

def start():
    global ctx, vao_cache
    if ctx is None: ctx = moderngl.create_standalone_context(require=430)
    return ctx

def smooth_art(a, size=256):
    """the drawing of the game as soft colors, only used for marks such as the motif of a banner"""
    from PIL import Image
    a = np.asarray(a, 'float32') / 255; al = a[..., 3:]; from scipy.ndimage import distance_transform_edt as E
    at = E(al[..., 0] < .1, return_distances=False, return_indices=True); c = a[..., :3][at[0], at[1]]
    big = lambda q: np.asarray(Image.fromarray(q).resize((size, size), Image.BICUBIC))
    return np.dstack([big(c[..., i]) for i in range(3)] + [big(al[..., 0])]).clip(0, 1).astype('float32')

def render(code, size=128, over=4, spp=96, art=None, art2=None, batch=6, exposure=.66, params=(), fit=False, calm=False):
    start(); n = size * over; src = '#version 430\n' + ('#define CALM\n' if calm else '') + LIB + '\n' + code + '\n' + TRACE
    try: prog = ctx.program(vertex_shader=QUAD, fragment_shader=src)
    except moderngl.Error as e:
        import re; lines = src.split('\n'); m = re.search(r'0\((\d+)\)', str(e)); raise RuntimeError(str(e)[:1200] + '\n>> ' + (lines[int(m[1]) - 1] if m else ''))
    texs = []
    for i, a in enumerate((art, art2)):
        a = np.zeros((2, 2, 4), 'float32') if a is None else np.ascontiguousarray(a[::-1].astype('float32')); t = ctx.texture((a.shape[1], a.shape[0]), 4, a.tobytes(), dtype='f4'); t.repeat_x = t.repeat_y = i == 1; t.use(i); texs.append(t)
        if f'art{i or ""}' in prog: prog[f'art{i or ""}'] = i
    if fit and 'view' in prog:  # a quick look from further away, then the camera is set so that the whole thing fills the picture
        s, far = 72, 1.6; look = ctx.texture((s, s), 4, dtype='f4'); f = ctx.framebuffer([look]); f.use(); f.clear(0, 0, 0, 0); ctx.disable(moderngl.BLEND); prog['pixel'] = 2.0 / s; prog['view'] = (0, 0, far); prog['seed'] = 5; prog['count'] = 4; v = ctx.vertex_array(prog, []); v.render(moderngl.TRIANGLES, vertices=3)
        w = np.frombuffer(f.read(components=4, dtype='f4'), 'float32').reshape(s, s, 4)[..., 3] > .5; prog['view'] = (0, 0, 1)
        if w.any():
            at = lambda q: ((np.flatnonzero(q)[[0, -1]] + [0, 1]) / s * 2 - 1) * far; x, y = at(w.any(0)), at(w.any(1)); r = max(x[1] - x[0], y[1] - y[0]) / 2; edge = max(-x[0], x[1], -y[0], y[1])
            if edge > .985 or r < .80: prog['view'] = (x.mean(), y.mean(), max(r / .95, .55))
        for q in (look, f, v): q.release()
    acc = ctx.texture((n, n), 4, dtype='f4'); fbo = ctx.framebuffer([acc]); fbo.use(); fbo.clear(0, 0, 0, 0); ctx.enable(moderngl.BLEND); ctx.blend_func = moderngl.ONE, moderngl.ONE
    vao = ctx.vertex_array(prog, []); done = 0
    if 'pixel' in prog: prog['pixel'] = 2.0 / n
    for k, v in params:
        if k in prog: prog[k] = v
    while done < spp:
        prog['seed'] = done * 7919 + 13; prog['count'] = min(batch, spp - done); vao.render(moderngl.TRIANGLES, vertices=3); ctx.finish(); done += batch
    a = np.frombuffer(fbo.read(components=4, dtype='f4'), 'float32').reshape(n, n, 4)[::-1] / spp
    for x in texs + [acc, fbo, vao, prog]: x.release()
    a = a.reshape(size, over, size, over, 4).mean((1, 3)); al = a[..., 3:]; c = a[..., :3] / np.maximum(al, 1e-4) * exposure
    # like film: bright places turn white softly
    c = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2)
    al = np.clip((al - .04) / .92, 0, 1); return np.dstack([c, al])

def bleed(im):
    """gives the empty place around a thing its color, so that no dark edge appears when the picture is made smaller"""
    from scipy.ndimage import distance_transform_edt as E
    at = E(im[..., 3] < .5, return_distances=False, return_indices=True); o = im.copy(); w = im[..., 3:4]; o[..., :3] = im[..., :3] * w + im[..., :3][at[0], at[1]] * (1 - w); return o
