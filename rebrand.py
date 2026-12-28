"""Apply your OS name and look to a ReactOS 0.4.16 source tree.
Usage: python rebrand.py <source-folder>   (run once, on a clean tree)"""
import json, re, shutil, struct, sys
from pathlib import Path
from PIL import Image, ImageFont
from art import logo as logo_art

kit = Path(__file__).parent
src = Path(sys.argv[1])
cfg = json.loads((kit / "myos.json").read_text(encoding="utf-8"))
NAME = cfg["name"]
if not re.fullmatch(r"[A-Za-z0-9 ]{1,16}", NAME):
    sys.exit("name: 1-16 English letters, digits or spaces")

def edit(path, fn):
    p = src / path
    raw = p.read_bytes()
    enc = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
    old = raw.decode(enc, errors="surrogateescape")
    new = "".join(fn(l) for l in old.splitlines(keepends=True))
    if new == old:
        sys.exit(f"nothing changed in {path} (already rebranded?)")
    p.write_bytes(new.encode(enc, errors="surrogateescape"))
    print("updated", path)

def quoted(line):
    # keep credits and copyright text as they are
    if re.search(r"ReactOS Team|brought to you|Copyright", line, re.I):
        return line
    return re.sub(r'"[^"\n]*"', lambda m: m[0].replace("ReactOS", NAME), line)

# Boot menu
for f in ("boot/bootdata/bootcd.ini",):
    edit(f, lambda l: l.replace("ReactOS", NAME) if l.startswith("TitleText=") else quoted(l))
# Setup, login, shell and shutdown text
for f in ("boot/bootdata/txtsetup.sif",
          "dll/win32/msgina/lang/en-US.rc",
          "dll/win32/shell32/lang/en-US.rc",
          "base/setup/reactos/lang/en-US.rc"):
    edit(f, lambda l: l if l.lstrip().startswith("#include") else quoted(l))
# Product name in the registry
edit("boot/bootdata/hivesft.inf",
     lambda l: l.replace('"ReactOS"', f'"{NAME}"') if '"ProductName"' in l else l)

def font(size):
    for f in ("arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)

def fitted(draw, width):
    size = 48
    while size > 10 and draw.textlength(NAME, font=font(size)) > width:
        size -= 2
    return font(size)

# Boot logo: 190x224, 16 colours (black first, white last, dark to light)
art = logo_art(NAME, 760, 896, boot=True).resize((190, 224), Image.LANCZOS)
q = art.quantize(14, dither=Image.Dither.NONE)
p = q.getpalette()[:42]
cols = sorted((tuple(p[i:i+3]) for i in range(0, len(p), 3)),
              key=lambda c: .3*c[0] + .6*c[1] + .1*c[2])
cols = [(0, 0, 0)] + cols + [(255, 255, 255)] * (15 - len(cols))
ref = Image.new("P", (1, 1))
ref.putpalette([v for c in cols for v in c])
img = art.quantize(palette=ref, dither=Image.Dither.FLOYDSTEINBERG)
rows = bytearray()
for y in range(223, -1, -1):
    px = [min(img.getpixel((x, y)), 15) for x in range(190)]
    rows += bytes(px[i] << 4 | px[i+1] for i in range(0, 190, 2)).ljust(96, b"\0")
table = b"".join(bytes((c[2], c[1], c[0], 0)) for c in cols)
head = struct.pack("<2sIHHI", b"BM", 118 + len(rows), 0, 0, 118)
info = struct.pack("<IiiHHIIiiII", 40, 190, 224, 1, 4, 0, len(rows), 0, 0, 16, 16)
(src / "ntoskrnl/inbv/resources/logo.bmp").write_bytes(head + info + table + rows)
print("new boot logo")

# Desktop wallpaper (replaces the default one)
logo_art(NAME, 1024, 768).save(src / "modules/wallpapers/Nebula.bmp")
print("new wallpaper")

# Your own files win: overlay/<same path as in the source>
for f in (kit / "overlay").rglob("*"):
    if f.is_file() and f.name != "README.txt":
        dest = src / f.relative_to(kit / "overlay")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
        print("overlay", dest)
