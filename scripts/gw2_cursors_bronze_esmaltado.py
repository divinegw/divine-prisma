"""Aplica as oito paletas ao esmalte e exporta os cursores Bronze esmaltado."""

import numpy as np
from PIL import Image, ImageColor

from gw2_cursors_raster import main


ENAMEL = {
    "roxo": ("#170d28", "#4f2185", "#7e41c5", "#bb82f2", "#f5e8ff"),
    "ciano": ("#041b2a", "#0d5975", "#169fc2", "#6bd8ef", "#e3fbff"),
    "dourado": ("#292005", "#74600b", "#c89e1b", "#f6d452", "#fff4bd"),
    "perola": ("#231820", "#79605C", "#DCC2A2", "#FFF2D3", "#FFFFFB"),
    "prata": ("#171f28", "#4d6375", "#8299ae", "#bacad6", "#f7fbff"),
    "rosa": ("#281024", "#80234e", "#c83d7b", "#ff91b9", "#ffe7ef"),
    "vermelho": ("#290c17", "#891e2c", "#cb293d", "#f3767e", "#ffe8dd"),
}


def recolor(sprite, color, region=None):
    if color == "verde":
        return sprite
    pixels = np.array(sprite)
    visible = pixels[..., 3] > 0
    if region is not None:
        visible &= region
    rgb = pixels[visible, :3].astype(np.float32)
    red, green, blue = rgb.T
    # Conserva o bronze, o couro e os reflexos neutros. A mistura acompanha as bordas do esmalte.
    chroma = np.minimum(green - red, 2 * (green - blue))
    amount = np.clip((chroma - 3) / 23, 0, 1)
    light = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    ramp = np.array([ImageColor.getrgb(stop) for stop in ENAMEL[color]])
    tinted = np.stack([np.interp(light, [0, 58, 113, 176, 255], channel) for channel in ramp.T], axis=1)
    mixed = rgb + (tinted - rgb) * amount[:, None]
    pixels[visible, :3] = np.rint(mixed).astype(np.uint8)
    return Image.fromarray(pixels)


if __name__ == "__main__":
    main("Bronze esmaltado", recolor)
