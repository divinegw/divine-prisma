"""Renderização compartilhada das edições da Divine Prisma feitas com mestres raster."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage


SIZES = (32, 48, 64, 96, 128)
MASTER = 640
ART_SCALE = 0.90
HALO_ART_SCALE = 0.80  # acompanha ESCALA_SEM_HALO do instalador
HALO_RADIUS = 0.033 * MASTER
COLOR_NAMES = {
    "roxo": "Roxo", "ciano": "Ciano", "dourado": "Dourado", "prata": "Prata", "perola": "Pérola",
    "rosa": "Rosa", "verde": "Verde", "vermelho": "Vermelho",
}
POINTED = {
    "seta", "fala", "engrenagem", "lupa", "martelo", "girar",
    "alvo", "reviver", "craft-perto", "craft-longe",
}
ROTATIONS = {"redim-v": 90, "redim-diag1": -45, "redim-diag2": 45}
LABELS = {
    "seta": "Seta", "fala": "Conversar",
    "engrenagem": "Interagir", "lupa": "Inspecionar", "martelo": "Martelo", "reviver": "Reviver",
    "mao-aberta": "Pegar", "mao-fechada": "Agarrar", "mao-apontar": "Apontar",
    "mao-ajuste": "Ajustar", "girar": "Girar", "craft-perto": "Reciclar",
    "craft-longe": "Reciclagem indisponível", "alvo": "Alvo", "mira": "Mira",
    "alvo-area": "Alvo de área", "redim-h": "Horizontal", "redim-v": "Vertical",
    "redim-diag1": "Diagonal descendente", "redim-diag2": "Diagonal ascendente",
}


def significant_components(alpha):
    labels, _ = ndimage.label(alpha >= 96, structure=np.ones((3, 3)))
    areas = np.bincount(labels.ravel())
    areas[0] = 0
    return labels, np.flatnonzero(areas >= max(16, areas.max() * 0.003))


def read_sprite(path):
    with Image.open(path) as source:
        if source.mode != "RGBA" or source.getchannel("A").getextrema() != (0, 255):
            raise ValueError(f"O mestre precisa de um canal alfa válido: {path}")
        pixels = np.array(source)
    alpha = pixels[..., 3]
    labels, ids = significant_components(alpha)
    ink = np.isin(labels, ids)
    if not ink.any() or any(edge.any() for edge in (ink[0], ink[-1], ink[:, 0], ink[:, -1])):
        raise ValueError(f"Mestre vazio ou encostado na borda: {path}")
    # Conserva a suavização próxima ao desenho e elimina resíduos de alfa no fundo.
    fringe = max(2, round(alpha.shape[0] / 180))
    clean = ndimage.binary_dilation(ink, iterations=fringe)
    alpha[~clean | (alpha <= 1)] = 0
    pixels[alpha == 0] = 0
    sprite = Image.fromarray(pixels)
    return sprite.crop(sprite.getbbox(alpha_only=True))


def salvage_arrows(sprite):
    labels, ids = significant_components(np.asarray(sprite.getchannel("A")))
    if len(ids) != 3:
        raise ValueError("A reciclagem precisa de um ponteiro e duas setas separadas.")
    largest = max(ids, key=lambda component: np.count_nonzero(labels == component))
    arrows = np.isin(labels, ids[ids != largest])
    return ndimage.binary_dilation(arrows, iterations=12)


def adjust_hand(hand, vertical_arrow):
    height = round(hand.height * 0.83)
    width = round(vertical_arrow.width * height / vertical_arrow.height)
    gap = round(hand.height * 0.07)
    sprite = Image.new("RGBA", (hand.width + gap + width, hand.height))
    sprite.alpha_composite(hand)
    arrow = vertical_arrow.resize((width, height), Image.Resampling.LANCZOS)
    sprite.alpha_composite(arrow, (hand.width + gap, (hand.height - height) // 2))
    return sprite


def click_point(name, sprite):
    alpha = np.asarray(sprite.getchannel("A"))
    if name == "mao-aberta":
        return sprite.width * 0.49, sprite.height * 0.30
    y, x = np.nonzero(alpha >= 96)
    if name in POINTED:
        tip = (x + y) == (x + y).min()
        return x[tip].mean(), y[tip].mean()
    if name in ("mao-apontar", "mao-ajuste"):
        if name == "mao-ajuste":
            hand = x < sprite.width * 0.68
            x, y = x[hand], y[hand]
        tip = y <= y.min() + 2
        return x[tip].mean(), y[tip].mean()
    return None  # as miras, a mão fechada e as setas de redimensionar ficam centradas


def with_halo(ink):
    solid = np.asarray(ink.getchannel("A")) >= 128
    holes = ndimage.binary_fill_holes(solid) & ~solid
    dist = ndimage.distance_transform_edt(~solid)
    band = np.clip(HALO_RADIUS - dist + 0.5, 0, 1)
    fade = np.clip(1 - (dist - HALO_RADIUS) / (0.008 * MASTER), 0, 1) ** 2
    opacity = np.maximum(0.97 * band, 0.30 * fade)
    opacity[holes] = 0
    halo = Image.new("RGBA", ink.size, "white")
    halo.putalpha(Image.fromarray(np.uint8(opacity * 255 + 0.5)))
    return Image.alpha_composite(halo, ink)


def frame(name, sprite, has_halo, shared_extent=None, pearl_edge=None):
    fraction = ART_SCALE * (HALO_ART_SCALE if has_halo else 1)
    scale = MASTER * fraction / (shared_extent or max(sprite.size))
    width, height = (round(value * scale) for value in sprite.size)
    if name in POINTED:
        x = y = round((1 - fraction) * MASTER / 2)
    else:
        x, y = (MASTER - width) // 2, (MASTER - height) // 2
    ink = Image.new("RGBA", (MASTER, MASTER))
    ink.alpha_composite(sprite.resize((width, height), Image.Resampling.LANCZOS), (x, y))
    if pearl_edge:
        # Faixa interna antes do halo. O alfa e o ponto de clique ficam intactos.
        rgb = np.array(ink)
        distance = ndimage.distance_transform_edt(rgb[..., 3] >= 96)
        strength = .91 * np.clip((MASTER * fraction * .021 - distance) / 5, 0, 1)
        mask = (strength > 0) & (rgb[..., 3] > 0)
        mix = strength[mask, None]
        rgb[mask, :3] = np.rint(rgb[mask, :3] * (1-mix) + pearl_edge * mix).astype(np.uint8)
        ink = Image.fromarray(rgb)
    tip = click_point(name, sprite)
    hotspot = None if tip is None else (x + tip[0] * width / sprite.width, y + tip[1] * height / sprite.height)
    return (with_halo(ink) if has_halo else ink), hotspot


def export_cursor(out, manifest, name, sprite, color="verde", shared_extent=None, pearl_edge=None):
    (out / name).mkdir(exist_ok=True)
    for has_halo in (False, True):
        art, point = frame(name, sprite, has_halo, shared_extent, pearl_edge)
        tag = f"{color}-brilho" if has_halo else color
        for size in SIZES:
            path = f"{name}/gw2-{name}-{tag}-{size}.png"
            export = art.resize((size, size), Image.Resampling.LANCZOS)
            hotspot = [round(value * size / MASTER) for value in point] if point else [size // 2] * 2
            export.save(out / path, optimize=True)
            manifest[path] = {"size": size, "hotspot": hotspot}


def font(size, bold=False):
    try:
        return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def preview(pack, edition, base="verde"):
    canvas = Image.new("RGB", (1160, 985), "#101d1b")
    draw = ImageDraw.Draw(canvas)
    draw.text((28, 17), f"Divine Prisma · {edition}", font=font(35, True), fill="#eef9f3")
    draw.text((30, 65), "20 cursores · 8 cores · versões normal e com halo branco",
              font=font(16), fill="#a9c9bb")
    for i, (color, label) in enumerate(COLOR_NAMES.items()):
        x = 24 + i * 140
        draw.rounded_rectangle((x, 105, x + 134, 213), radius=10, fill="#182925")
        draw.text((x + 67, 124), label, font=font(14, True), fill="#d2eadf", anchor="mm")
        for offset, name in enumerate(("seta", "martelo", "reviver")):
            with Image.open(pack / name / f"gw2-{name}-{color}-48.png") as sprite:
                canvas.paste(sprite, (x + 43 * offset, 147), sprite)
    draw.text((30, 235), f"Todos os desenhos em {base} · 96 px e 48 px com e sem halo",
              font=font(16), fill="#a9c9bb")
    for i, (name, label) in enumerate(LABELS.items()):
        x = 26 + (i % 7) * 159 + (79 if i >= 14 else 0)
        y = 270 + (i // 7) * 209
        draw.rounded_rectangle((x, y, x + 151, y + 199), radius=10, fill="#182925")
        draw.text((x + 76, y + 17), label, font=font(12, True), fill="#d2eadf", anchor="mm")
        for left, top, size, tag, fill in (
            (x + 28, y + 32, 96, base, None),
            (x + 22, y + 137, 48, base, "#30463f"),
            (x + 81, y + 137, 48, base+"-brilho", "#d3e5de"),
        ):
            if fill:
                draw.rounded_rectangle((left - 3, top - 3, left + size + 3, top + size + 3), radius=7, fill=fill)
            with Image.open(pack / name / f"gw2-{name}-{tag}-{size}.png") as sprite:
                canvas.paste(sprite, (left, top), sprite)
    with Image.open(pack / "seta/gw2-seta-vermelho-48.png") as enemy:
        canvas.paste(enemy, (31, 913), enemy)
    draw.text((91, 929), "Seta de inimigo em vermelho", font=font(15), fill="#b5d3c5")
    draw.text((1126, 929), "32 · 48 · 64 · 96 · 128 px", font=font(15), fill="#b5d3c5", anchor="ra")
    canvas.save(pack / "_previa.png", optimize=True)


def render(masters, out, edition, recolor):
    out.mkdir(parents=True, exist_ok=True)
    derived = {*ROTATIONS, "craft-longe", "mao-ajuste"}
    sources = {name: read_sprite(masters / f"{name}.png") for name in LABELS
               if name not in derived}
    resize_arrow = sources["redim-h"]
    for name, angle in ROTATIONS.items():
        rotated = resize_arrow.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        sources[name] = rotated.crop(rotated.getbbox(alpha_only=True))
    sources["mao-ajuste"] = adjust_hand(sources["mao-apontar"], sources["redim-v"])
    salvage = sources["craft-perto"]
    arrows = salvage_arrows(salvage)
    manifest = {}
    for color, color_name in COLOR_NAMES.items():
        edge = None
        if color == "perola":
            edge = (41, 24, 59) if edition == "Magia espectral" else (52, 28, 17)
        for name, sprite in sources.items():
            if name == "craft-perto":
                continue
            shared = max(resize_arrow.size) if name in ROTATIONS else None
            export_cursor(out, manifest, name, recolor(sprite, color), color, shared_extent=shared, pearl_edge=edge)
        available = recolor(salvage, color, ~arrows)
        export_cursor(out, manifest, "craft-perto", available, color, pearl_edge=edge)
        export_cursor(out, manifest, "craft-longe", recolor(available, "vermelho", arrows), color, pearl_edge=edge)
        print(f"{color_name} exportado", flush=True)
    (out / "hotspots.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    preview(out, edition)
    print(f"{len(manifest)} PNGs em {out}")


def main(edition, recolor):
    parser = argparse.ArgumentParser(description=f"Renderiza a edição {edition} da Divine Prisma.")
    parser.add_argument("mestres", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    render(args.mestres, args.saida, edition, recolor)
