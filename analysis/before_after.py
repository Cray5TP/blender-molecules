"""Builds assets/before-after.png: benzene as a bare list of atom coordinates vs. the ball-and-stick scene blender_molecules builds from it.
The After panel is rendered by examples/render_demos.py (Eevee, offline structure, 640 px).

    BLENDER=/path/to/blender python analysis/before_after.py        (BLENDER defaults to `blender` on PATH)"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from blender_molecules import chem, structures

def compose(before, after, cap_b, cap_a, out, W=1600, pad=30):
    """Two labelled panels (Before / After) with a wrapped caption under each, dark background."""
    pw = (W - 3 * pad) // 2
    f = lambda s: ImageFont.load_default(s)
    def wrap(t, font):
        lines, cur = [], ""
        for w in t.split():
            if font.getlength((cur + " " + w).strip()) > pw: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        return "\n".join(lines + [cur])
    ims = []
    for im in (before, after):
        im = im.convert("RGB"); ims.append(im.resize((pw, round(im.height * pw / im.width)), Image.Resampling.LANCZOS))
    ph = max(i.height for i in ims)
    caps = [wrap(c, f(22)) for c in (cap_b, cap_a)]
    ch = max(c.count("\n") + 1 for c in caps) * 30
    can = Image.new("RGB", (W, pad + 56 + ph + 18 + ch + pad), (28, 30, 34)); d = ImageDraw.Draw(can)
    for i, (im, label, cap) in enumerate(zip(ims, ("Before", "After"), caps)):
        x = pad + i * (pw + pad)
        d.text((x, pad), label, font=f(34), fill=(240, 240, 240))
        can.paste(im, (x, pad + 56))
        d.multiline_text((x, pad + 56 + ph + 18), cap, font=f(22), fill=(175, 180, 190), spacing=6)
    can.save(out)


atoms = structures.benzene()
bonds = chem.guess_bonds(atoms)
lines = ["element      x        y        z"] + [f"  {e:<2}   {x:8.4f} {y:8.4f} {z:8.4f}" for e, (x, y, z) in atoms]
mono = ImageFont.load_default(26)
raw = Image.new("RGB", (640, 640), (20, 22, 26))
d = ImageDraw.Draw(raw)
for i, ln in enumerate(lines):
    d.text((40, 40 + i * 40), ln, font=mono, fill=(190, 200, 190) if i else (120, 130, 140))

exe = os.environ.get("BLENDER") or shutil.which("blender")
if not exe:
    sys.exit("set BLENDER=/path/to/blender")
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([exe, "-b", "--factory-startup", "-P", str(ROOT / "examples" / "render_demos.py"), "--", "--out", tmp,
                    "--only", "benzene", "--offline", "--size", "640"], check=True, capture_output=True)
    after = Image.open(f"{tmp}/benzene.png").convert("RGB")
compose(raw, after,
        f"What you start with: {len(atoms)} atoms as bare element and xyz coordinates. No bonds, no picture.",
        f"blender_molecules: {len(bonds)} bonds found from the distances, ball-and-stick geometry, camera and lights, rendered with Eevee.",
        ROOT / "assets" / "before-after.png")
