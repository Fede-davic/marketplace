"""Foto de casa -> foto de estudio. Uso: python estudio.py FOTO SALIDA.jpg [--claro] [--alto]
El producto queda igual: solo cambia el fondo, la sombra y la luz general."""
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps
from scipy import ndimage


def recorte(ruta):
    from rembg import new_session, remove
    foto = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    foto.thumbnail((2400, 2400))
    im = remove(foto, session=new_session("isnet-general-use"), post_process_mask=True)
    a = np.asarray(im)[..., 3]
    # si la foto tiene otras cosas atrás, queda solo la más grande
    n, z = ndimage.label(a > 40)[::-1]
    if n > 1:
        a = np.where(ndimage.binary_dilation(z == np.bincount(z.ravel())[1:].argmax() + 1, iterations=2), a, 0).astype(np.uint8)
        im.putalpha(Image.fromarray(a))
        print("Ojo: había más de una cosa; quedó solo la más grande.")
    ys, xs = np.where(a > 40)
    if len(xs) < a.size * .005:
        sys.exit("No se distingue el producto: probá con otra foto.")
    im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    r, g, b, al = im.split()
    al = al.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    return Image.merge("RGBA", (r, g, b, al))


def fondo(w, h, claro, cx, cy, piso):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    luz = np.exp(-(((x - cx) / (w * .52)) ** 2 + ((y - cy) / (h * .30)) ** 2))
    mesa = np.clip((y - piso) / (h * .10), 0, 1)
    if claro:
        v = 196 + 46 * luz + 6 * mesa
        c = np.stack([v, v, v * 1.004], -1)
    else:
        charco = np.exp(-(((x - cx) / (w * .46)) ** 2 + ((y - piso - h * .10) / (h * .13)) ** 2))
        v = 13 + 62 * luz * (1 - .55 * mesa) + 40 * charco * mesa
        c = np.stack([v * .97, v, v * 1.05], -1)
    c += np.random.default_rng(7).normal(0, 1.1, (h, w, 1))
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).convert("RGBA")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    claro, alto = "--claro" in sys.argv, "--alto" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    p = recorte(args[0])
    W, H = (1440, 2560) if alto else (1600, 1600)
    k = min(W * .74 / p.width, H * .62 / p.height)
    p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    x0, y0, q = (W - p.width) // 2, (H - p.height) // 2, p.height
    f = fondo(W, H, claro, W / 2, y0 + q * .30, y0 + q * .55)
    al = np.asarray(p)[..., 3].astype(np.float32) / 255
    mascara = Image.fromarray((al * 255).astype(np.uint8))

    # tres sombras con la forma del producto: ambiente, apoyo y contacto
    for baja, borr, fuerza in ((.10, .075, .55 if claro else .85), (.035, .022, .60 if claro else .95), (.012, .006, .55 if claro else .9)):
        s = Image.new("L", (W, H), 0)
        s.paste(mascara, (x0, round(y0 + q * baja)))
        s = s.filter(ImageFilter.GaussianBlur(q * borr)).point(lambda v, z=fuerza: round(v * z))
        f.paste((0, 0, 0, 255), (0, 0, W, H), s)

    # luz pareja de estudio (el color no se toca) y, en el fondo oscuro, un filo de luz que separa el borde
    c = np.asarray(p)[..., :3].astype(np.float32) / 255
    c = np.clip((c - .02) * 1.12, 0, 1) ** .94
    if not claro:
        bl = np.asarray(mascara.filter(ImageFilter.GaussianBlur(max(3, q * .008))), np.float32) / 255
        gy, gx = np.gradient(bl)
        borde = np.clip(gy * .95 + np.abs(gx) * .35, 0, None)
        borde = borde / (borde.max() + 1e-6) * al
        c = np.clip(c + borde[..., None] * np.array([.30, .33, .37]), 0, 1)
    f.alpha_composite(Image.fromarray(np.dstack([c * 255, al * 255]).astype(np.uint8), "RGBA"), (x0, y0))
    f.convert("RGB").save(args[1], quality=95)
    print("Guardada en", args[1])


main()
