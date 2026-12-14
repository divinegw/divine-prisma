"""Triagem de contraste dos PNGs. Executar após gerar os três packs."""
import base64
import csv
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from gw2_cursors_raster import SIZES, COLOR_NAMES, LABELS, frame, read_sprite

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "visibilidade"
EDITIONS = ("classico", "magia-espectral", "bronze-esmaltado")
PALETTES = {
    "sombra": ("101320", "384060", "977acf"),
    "neve": ("a3bacd", "ecfaff", "ffffff"),
    "fogo": ("541628", "ed4814", "ffed94"),
    "veneno": ("052734", "4cc345", "daff9e"),
    "gelo": ("123477", "41c9ed", "edfaff"),
    "multidao": ("251b36", "957482", "fffddd"),
}
v = np.arange(256) / 255
LINEAR = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
WEIGHTS = np.array([.2126, .7152, .0722])


def scenes():
    rng = np.random.default_rng(142)
    y, x = np.indices((256, 256))
    for colors in PALETTES.values():
        palette = np.array([list(bytes.fromhex(c)) for c in colors])
        field = .5 + .23*np.sin(x/19 + y/27) + .18*np.cos(y/9 - x/12)
        field += rng.normal(0, .065, x.shape)
        rgb = np.stack([np.interp(field, [0, .55, 1], channel)
                        for channel in palette.T], axis=-1)
        for _ in range(14):
            a, b, radius = rng.integers(12, 245, 3)
            ring = abs(np.hypot(x-a, y-b) - radius/2) < rng.uniform(1, 4)
            rgb[ring] = palette[rng.choice([0, 2])]
        yield rgb.astype(np.uint8)


def samples():
    for edition in EDITIONS:
        folder = ROOT / "pack" / edition
        manifest = json.loads((folder / "hotspots.json").read_text(encoding="utf8"))
        for name in LABELS:
            for color in COLOR_NAMES:
                for halo in ("", "-brilho"):
                    for size in SIZES:
                        key = f"{name}/gw2-{name}-{color}{halo}-{size}.png"
                        with Image.open(folder / key) as im:
                            assert im.size == (size, size), key
                            yield edition, name, color, bool(halo), im.convert("RGBA"), manifest[key]["hotspot"]
    sprite = read_sprite(ROOT / "docs/estudos/prisma-verde/gw2-seta-angular-mosaico.png")
    for halo in (False, True):
        art, tip = frame("seta", sprite, halo)
        for size in SIZES:
            yield ("mosaico", "seta", "verde", halo,
                   art.resize((size, size), Image.Resampling.LANCZOS),
                   [round(t * size / art.width) for t in tip])


def luminance(rgb):
    return LINEAR[rgb] @ WEIGHTS + .05


def measure(im, tip, backgrounds, light):
    pixels = np.asarray(im)
    y, x = np.nonzero(pixels[:, :, 3] >= 16)
    rgb = pixels[y, x, :3].astype(np.float32)
    alpha = pixels[y, x, 3:4].astype(np.float32) / 255
    # Cada posição fixa o ponto de clique, mesmo quando muda o tamanho da arte.
    row = (np.array([52, 101, 159, 208])[:, None] + y - tip[1]) % 256
    col = (np.array([175, 54, 203, 96])[:, None] + x - tip[0]) % 256
    bg = backgrounds[:, row, col]
    before = light[:, row, col]
    after = luminance(np.rint(bg + alpha * (rgb - bg)).astype(np.uint8))
    ratio = np.maximum(before, after) / np.minimum(before, after)
    return (ratio >= 3).sum(axis=2).mean(axis=1), int((pixels[:, :, 3] >= 128).sum())


def main():
    OUT.mkdir(exist_ok=True)
    backgrounds = np.stack(list(scenes()))
    light = luminance(backgrounds)
    arrows = []
    with (OUT / "medidas.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["edicao", "desenho", "cor", "aparencia", "px", "area", *PALETTES, "minimo"])
        for edition, name, color, halo, im, tip in samples():
            scores, area = measure(im, tip, backgrounds, light)
            style = "branco" if halo else "normal"
            writer.writerow([edition, name, color, style, im.width, area, *scores, min(scores)])
            if name == "seta" and color == "verde" and im.width in (48, 64):
                stream = io.BytesIO()
                im.save(stream, format="PNG")
                arrows.append(dict(edition=edition, style=style, size=im.width, tip=tip,
                                   png=base64.b64encode(stream.getvalue()).decode()))
    write_arrows(arrows)


def write_arrows(arrows):
    """Adicionar as propostas à busca visual sem alterar a série histórica do CSV."""
    entries = []
    for arrow in arrows:
        entries.append(dict(arrow, version="original"))
        folder = OUT / "propostas" / arrow["edition"]
        tag = "-brilho" if arrow["style"] == "branco" else ""
        key = f"seta/gw2-seta-verde{tag}-{arrow['size']}.png"
        info = json.loads((folder / "hotspots.json").read_text(encoding="utf8"))[key]
        entries.append(dict(arrow, version="proposta", tip=info["hotspot"],
                            png=base64.b64encode((folder / key).read_bytes()).decode()))
    (OUT / "setas.js").write_text("const setas = " + json.dumps(entries, indent=2) + ";\n", encoding="utf8")


if __name__ == "__main__":
    main()
