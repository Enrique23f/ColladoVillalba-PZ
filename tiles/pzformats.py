"""Read/write Project Zomboid tile definitions (tdef) and texture packs (PZPK v1)."""
import struct, io

def _i(f): return struct.unpack("<i", f.read(4))[0]
def _line(f):
    b = bytearray()
    while (c := f.read(1)) not in (b"\n", b""): b += c
    return b.decode("utf8")
def _s(f): return f.read(_i(f)).decode("utf8")

def read_tdef(path):
    f = open(path, "rb"); assert f.read(4) == b"tdef"; ver = _i(f); out = []
    for _ in range(_i(f)):
        name, image = _line(f), _line(f); w, h, tid, n = _i(f), _i(f), _i(f), _i(f)
        tiles = [{_line(f): _line(f) for _ in range(_i(f))} for _ in range(n)]
        out.append(dict(name=name, image=image, w=w, h=h, id=tid, tiles=tiles))
    return ver, out

def write_tdef(path, sets):
    o = io.BytesIO(); o.write(b"tdef" + struct.pack("<ii", 1, len(sets)))
    for s in sets:
        o.write((s["name"] + "\n" + s["image"] + "\n").encode())
        o.write(struct.pack("<iiii", s["w"], s["h"], s["id"], len(s["tiles"])))
        for t in s["tiles"]:
            o.write(struct.pack("<i", len(t)))
            for k, v in t.items(): o.write(f"{k}\n{v}\n".encode())
    open(path, "wb").write(o.getvalue())

def read_pack(path):
    f = open(path, "rb"); assert f.read(4) == b"PZPK"; ver = _i(f); pages = []
    for _ in range(_i(f)):
        name = _s(f); n = _i(f); mask = _i(f)
        entries = [(_s(f), *struct.unpack("<8i", f.read(32))) for _ in range(n)]
        png = f.read(_i(f)); pages.append((name, mask, entries, png))
    return ver, pages

def write_pack(path, pages):
    """pages: [(name, png_bytes, [(sprite, x, y, w, h, ox, oy, fw, fh)])]"""
    o = io.BytesIO(); o.write(b"PZPK" + struct.pack("<ii", 1, len(pages)))
    for name, png, entries in pages:
        b = name.encode(); o.write(struct.pack("<i", len(b)) + b + struct.pack("<ii", len(entries), 1))
        for e in entries:
            b = e[0].encode(); o.write(struct.pack("<i", len(b)) + b + struct.pack("<8i", *e[1:]))
        o.write(struct.pack("<i", len(png)) + png)
    open(path, "wb").write(o.getvalue())
