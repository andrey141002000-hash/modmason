"""Dependency-free PNG generation + procedural Minecraft-style textures."""
import zlib, struct, os


def write_png(path, w, h, pixels):
    """pixels: list of (r,g,b,a), row-major, length w*h."""
    raw = b''
    for y in range(h):
        raw += b'\x00'
        for x in range(w):
            raw += bytes(pixels[y * w + x])

    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 9)) +
           chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)


def hexrgb(h, default=(120, 120, 120)):
    try:
        h = (h or '').lstrip('#')
        if len(h) == 6:
            return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    except Exception:
        pass
    return default + (255,) if len(default) == 3 else default


def _shade(c, m):
    r, g, b, a = c
    return (max(0, min(255, int(r * m))),
            max(0, min(255, int(g * m))),
            max(0, min(255, int(b * m))), a)


def _new(w, h):
    return [(0, 0, 0, 0)] * (w * h)


def _px(px, w, h, x, y, c):
    if 0 <= x < w and 0 <= y < h:
        px[y * w + x] = c


def _rect(px, w, h, x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[y * w + x] = c


def item_texture(primary, secondary, accent, shape='gem'):
    w = h = 16
    px = _new(w, h)
    base, edge, shine = primary, secondary, accent
    if shape == 'gem':
        coords = [(7, 2), (8, 2), (6, 3), (7, 3), (8, 3), (9, 3), (5, 4), (6, 4), (7, 4),
                  (8, 4), (9, 4), (10, 4), (5, 5), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5),
                  (6, 6), (7, 6), (8, 6), (9, 6), (6, 7), (7, 7), (8, 7), (9, 7),
                  (7, 8), (8, 8), (7, 9), (8, 9), (7, 10), (8, 10), (7, 11), (8, 11)]
        for x, y in coords:
            _px(px, w, h, x, y, base)
        for x, y in [(7, 3), (6, 4), (7, 4)]:
            _px(px, w, h, x, y, shine)
        out = list(px)
        for y in range(h):
            for x in range(w):
                if px[y * w + x] == (0, 0, 0, 0):
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and px[ny * w + nx] != (0, 0, 0, 0):
                            out[y * w + x] = edge
                            break
        return out
    # simple tool/bar shape
    pts = [(10, 2), (11, 2), (12, 3), (11, 3), (10, 3), (9, 4), (10, 4), (8, 5), (9, 5),
           (7, 6), (8, 6), (6, 7), (7, 7), (5, 8), (6, 8), (4, 9), (5, 9), (3, 10),
           (4, 10), (3, 11), (4, 11), (2, 12), (3, 12)]
    for x, y in pts:
        _px(px, w, h, x, y, base)
    for x, y in [(10, 2), (11, 2), (12, 3), (2, 12)]:
        _px(px, w, h, x, y, edge)
    return px


def block_texture(primary, secondary, accent):
    w = h = 16
    base = primary
    dark = secondary
    px = [base] * (w * h)
    for y in range(16):
        for x in range(16):
            if (x + y) % 4 == 0:
                px[y * w + x] = _shade(base, 1.12)
            if (x * 3 + y * 7) % 13 == 0:
                px[y * w + x] = _shade(base, 0.85)
    _rect(px, w, h, 0, 0, 16, 1, dark)
    _rect(px, w, h, 0, 15, 16, 16, dark)
    _rect(px, w, h, 0, 0, 1, 16, dark)
    _rect(px, w, h, 15, 0, 16, 16, dark)
    _rect(px, w, h, 5, 5, 11, 11, accent)
    _rect(px, w, h, 7, 7, 9, 9, _shade(accent, 1.6))
    return px


def mob_texture(base, dark, accent, eye):
    """Detailed 64x64 classic-biped texture matching the standard UV layout."""
    W = H = 64
    px = [(0, 0, 0, 0)] * (W * H)

    def face(x0, y0, x1, y1, m):
        c = _shade(base, m)
        for y in range(y0, y1):
            for x in range(x0, x1):
                _px(px, W, H, x, y, c)
        oc = dark
        for x in range(x0, x1):
            _px(px, W, H, x, y0, oc)
            _px(px, W, H, x, y1 - 1, oc)
        for y in range(y0, y1):
            _px(px, W, H, x0, y, oc)
            _px(px, W, H, x1 - 1, y, oc)

    # head
    face(8, 0, 16, 8, 1.15); face(16, 0, 24, 8, 0.6)
    face(0, 8, 8, 16, 0.8); face(8, 8, 16, 16, 1.0)
    face(16, 8, 24, 16, 0.85); face(24, 8, 32, 16, 0.7)
    for ex in (9, 13):
        for y in (10, 11):
            _px(px, W, H, ex, y, eye); _px(px, W, H, ex + 1, y, eye)
        _px(px, W, H, ex, 10, (255, 255, 255, 255))
    for x in range(9, 15):
        _px(px, W, H, x, 9, dark)
    for x in range(10, 14):
        _px(px, W, H, x, 13, dark)
    _px(px, W, H, 11, 14, dark); _px(px, W, H, 12, 14, dark)
    # body
    face(20, 16, 28, 20, 1.15); face(28, 16, 36, 20, 0.6)
    face(16, 20, 20, 32, 0.8); face(20, 20, 28, 32, 1.0)
    face(28, 20, 32, 32, 0.85); face(32, 20, 40, 32, 0.7)
    for y in range(23, 27):
        for x in range(23, 26):
            _px(px, W, H, x, y, accent)
    _px(px, W, H, 24, 24, (255, 255, 255, 255))
    for x in range(20, 28):
        _px(px, W, H, x, 29, dark); _px(px, W, H, x, 30, dark)
    _px(px, W, H, 23, 29, accent); _px(px, W, H, 24, 29, accent)
    # arms + legs
    for u in (40, 0):
        face(u + 4, 16, u + 8, 20, 1.1); face(u + 8, 16, u + 12, 20, 0.6)
        face(u, 20, u + 4, 32, 0.8); face(u + 4, 20, u + 8, 32, 1.0)
        face(u + 8, 20, u + 12, 32, 0.85); face(u + 12, 20, u + 16, 32, 0.7)
        for x in range(u + 4, u + 8):
            _px(px, W, H, x, 29, dark); _px(px, W, H, x, 30, dark); _px(px, W, H, x, 31, dark)
    # dither
    for y in range(32):
        for x in range(64):
            c = px[y * W + x]
            if c[3] != 0 and (x * 7 + y * 13) % 11 == 0:
                px[y * W + x] = _shade(c, 0.92)
    return px
