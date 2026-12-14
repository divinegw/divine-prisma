"""Renderiza os mestres Magia espectral nos tamanhos e contrastes da Divine Prisma."""

import numpy as np
from PIL import Image, ImageColor

from gw2_cursors_raster import main


COLORS = {
    "roxo": ("#190b28", "#46187c", "#8e39d2", "#c47cff", "#f6eaff"),
    "ciano": ("#041d32", "#10527e", "#0e97c4", "#53dbf1", "#e8fdff"),
    "dourado": ("#281405", "#714415", "#bd831d", "#ffcc61", "#fff3d4"),
    "perola": ("#1D1527", "#735E85", "#D8BFD3", "#FFF1D8", "#FFFFFC"),
    "prata": ("#13202a", "#425363", "#788c9e", "#bdccd7", "#f7fbff"),
    "rosa": ("#260c27", "#76214c", "#d24189", "#ff8fc0", "#ffe9f5"),
    "vermelho": ("#1b0511", "#740d21", "#d62140", "#ff6879", "#ffeee7"),
}


def recolor(sprite, color, region=None):
    if color == "verde":
        return sprite
    pixels = np.array(sprite)
    mask = pixels[..., 3] > 0
    if region is not None:
        mask &= region
    rgb = pixels[mask, :3]
    light = rgb @ np.array([0.2126, 0.7152, 0.0722])
    ramp = np.array([ImageColor.getrgb(stop) for stop in COLORS[color]])
    values = [0, 66, 123, 192, 255]
    pixels[mask, :3] = np.stack([np.interp(light, values, channel) for channel in ramp.T], axis=1)
    return Image.fromarray(pixels)


if __name__ == "__main__":
    main("Magia espectral", recolor)
