"""Gera as quatro edições a partir das pranchas de símbolos e dos mestres aprovados."""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor

from gw2_cursors_bronze_esmaltado import ENAMEL
from gw2_cursors_raster import (COLOR_NAMES, LABELS, ROTATIONS, adjust_hand, click_point,
                                export_cursor, preview, read_sprite)

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = {
    "orquidea": ("Orquídea", "rosa", .445),
    "celestial": ("Celestial", "dourado", .43),
    "eclipse-celestial": ("Eclipse Celestial", "dourado", .50),
    "lotus-ancestral": ("Lótus Ancestral", "rosa", .535),
}
GRID = ("fala", "engrenagem", "lupa", "girar", "mao-aberta", "mao-fechada",
        "mao-apontar", "redim-h", "alvo", "mira", "alvo-area", "reciclar")
RAMPS = dict(ENAMEL, verde=("#031d12", "#08653a", "#21b95d", "#8bec87", "#eeffdf"))

# Início do símbolo no quadro de 640 px. Compensa o recorte de cada seta
# para deixar cerca de 2–3 px entre as silhuetas na versão normal de 48 px.
OFFSETS = {
    "orquidea": dict(fala=162, engrenagem=162, lupa=178, girar=162, alvo=124, reciclar=296),
    "celestial": dict(fala=153, engrenagem=153, lupa=173, girar=85, alvo=121, reciclar=314),
    "eclipse-celestial": dict(fala=169, engrenagem=169, lupa=187, girar=139, alvo=153, reciclar=316),
    "lotus-ancestral": dict(fala=131, engrenagem=131, lupa=151, girar=129, alvo=75, reciclar=256),
}

# Nos martelos a seta já faz parte do mestre. Recorte isolado e escala.
HAMMERS = {
    "celestial": (109, 109, 1.40),
    "eclipse-celestial": (129, 154, 1.08),
    "lotus-ancestral": (180, 174, 1.14),
}


def enlarge_tip(hammer, width, height, scale):
    box = (0, 0, width, height)
    tip = hammer.crop(box)
    point = click_point("martelo", hammer)
    position = tuple(round(v*(1-scale)) for v in point)
    result = hammer.copy()
    result.paste((0, 0, 0, 0), box)
    result.alpha_composite(tip.resize((round(width*scale), round(height*scale)),
                                      Image.Resampling.LANCZOS), position)
    return result


def sources(slug, out):
    docs = ROOT / "docs"
    folder = docs / "edicoes" / slug
    originals = folder / "mestres"
    sprites = {k: read_sprite(originals / (k+".png")) for k in ("seta", "martelo", "reviver")}
    if slug in HAMMERS:
        sprites["martelo"] = enlarge_tip(sprites["martelo"], *HAMMERS[slug])
    # Limites nos espaços vazios entre os símbolos de cada prancha.
    xs = [0, 372, 722, 1065 if slug == "eclipse-celestial" else 1077, 1448]
    ys = [0, 364, 704 if slug in ("eclipse-celestial", "lotus-ancestral") else 719, 1086]
    with Image.open(folder / "simbolos.png") as sheet:
        for index, key in enumerate(GRID):
            y, x = divmod(index, 4)
            tile = sheet.crop((xs[x], ys[y], xs[x+1], ys[y+1]))
            if key in ("mao-fechada", "mao-apontar") and slug != "lotus-ancestral":
                if slug == "eclipse-celestial" and key == "mao-fechada":
                    sprites[key] = read_sprite(folder / "punho.png")
                    continue
                with Image.open(folder / "maos.png") as hands:
                    mid = hands.width // 2
                    left = 0 if key == "mao-fechada" else mid
                    tile = hands.crop((left, 0, left+mid, hands.height))
            path = out / (key+".png")
            tile.save(path)
            sprites[key] = read_sprite(path)
    for name, angle in ROTATIONS.items():
        rotated = sprites["redim-h"].rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        sprites[name] = rotated.crop(rotated.getbbox(alpha_only=True))
    sprites["mao-ajuste"] = adjust_hand(sprites["mao-apontar"], sprites["redim-v"])
    return sprites


# As flores mantêm a lâmina de marfim. Nas duas edições celestes
# a pérola substitui o ouro, preservando o céu e a lua.
PEARL = {
    "orquidea": ("#261020", "#915065", "#F5CEBC", "#FFEFDC", "#FFFFFC"),
    "lotus-ancestral": ("#221026", "#805379", "#E8C8C6", "#FFEDD8", "#FFFEF7"),
    "celestial": ("#171420", "#745953", "#DDB897", "#FFF3DC", "#FFFFFF"),
    "eclipse-celestial": ("#180F2F", "#655084", "#E2D3DF", "#FFF2DC", "#FFFFFE"),
}


def tint(sprite, base, color, slug):
    if base == color:
        return sprite
    data = np.array(sprite)
    visible = data[..., 3] > 0
    rgb = data[visible, :3].astype(np.float32)
    r, g, b = rgb.T
    # Preserva marfim e ferragens das flores e o fundo índigo das edições solares.
    chroma = np.minimum(r-g, b-g) if base == "rosa" else r-b
    amount = np.clip((chroma-3)/28, 0, 1) if base else np.ones_like(r)
    stops = np.array([ImageColor.getrgb(s) for s in (PEARL[slug] if color == "perola" else RAMPS[color])])
    v = rgb.max(axis=1)*.58 + rgb.min(axis=1)*.42
    target = np.stack([np.interp(v, [0, 65, 140, 211, 255], c) for c in stops.T], axis=1)
    data[visible, :3] = np.rint(rgb+(target-rgb)*amount[:, None]).astype(np.uint8)
    return Image.fromarray(data)


def pair(pointer, symbol, slug, name):
    result = Image.new("RGBA", (640, 640))
    salvage = name.startswith("craft-")
    size = 400 if salvage else 250
    start = OFFSETS[slug]["reciclar" if salvage else name]
    for image, side, offset in ((pointer, size, 0), (symbol, 640-start, start)):
        dims = tuple(round(d*side/max(image.size)) for d in image.size)
        result.alpha_composite(image.resize(dims, Image.Resampling.LANCZOS), (offset, offset))
    return result


def build(slug):
    from tempfile import TemporaryDirectory
    title, base, cross = EDITIONS[slug]
    out = ROOT / "pack" / slug
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp:
        sprites = sources(slug, Path(tmp))
    manifest = {}
    for color in COLOR_NAMES:
        pointer = tint(sprites["seta"], base, color, slug)
        for name in LABELS:
            if name.startswith("craft-"):
                state = "verde" if name == "craft-perto" else "vermelho"
                sprite = pair(pointer, tint(sprites["reciclar"], None, state, slug), slug, name)
            else:
                sprite = tint(sprites[name], base, color, slug)
                if name in ("fala", "engrenagem", "lupa", "girar", "alvo"):
                    sprite = pair(pointer, sprite, slug, name)
            extent = max(sprites["redim-h"].size) if name in ROTATIONS else None
            export_cursor(out, manifest, name, sprite, color, extent)
        print(title, color, flush=True)
    # Estas cruzes recebem o clique no centro, como nos protótipos.
    emblem = sprites["reviver"]
    for key, info in manifest.items():
        if key.startswith("reviver/"):
            side = info["size"]
            scale = .72 if "-brilho-" in key else .9
            info["hotspot"] = [side//2, round(side*((1-scale)/2+scale*cross*emblem.height/max(emblem.size)))]
    assert len(manifest) == 1600
    (out/"hotspots.json").write_text(json.dumps(manifest, indent=1)+"\n", encoding="utf8")
    preview(out, title, base)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edicao", choices=EDITIONS)
    args = parser.parse_args()
    if args.edicao:
        build(args.edicao)
    else:
        with ProcessPoolExecutor(max_workers=4) as pool:
            list(pool.map(build, EDITIONS))
