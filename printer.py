#!/usr/bin/env python3

import io
import subprocess

from escpos.escpos import Escpos
from escpos.printer import Usb
from PIL import Image, ImageOps


def new_XPC260H() -> Escpos:
    p = Usb(idVendor=0x1fc9, idProduct=0x2016, profile="default")

    # Setup profile for Xprinter XP-C260H:
    # setting by switches:
    dense_text = True  # switch 5, on=lower density (42 / 56 chars per line)
                    #           off=higher density (48 / 64 chars per line)
                    # (used only by p.block_text to not wrap words over the line end)
    # buzzer: controllable only by HW switch 2

    p.profile.profile_data["media"]["width"] = {"mm": 80, "pixels": 576}
    p.profile.profile_data["media"]["dpi"] = 203
    # images: bitImageColumn + bitImageRaster supported, graphics unsupported
    p.profile.profile_data["features"]["graphics"] = False
    # only partial cut supported
    p.profile.profile_data["features"]["paperFullCut"] = False
    # text density (used only by p.block_text)
    p.profile.profile_data["fonts"]["0"]["columns"] = 48 if dense_text else 42
    p.profile.profile_data["fonts"]["1"]["columns"] = 64 if dense_text else 56

    # Force to use Czech language codepage
    # (not needed, library will guess automatically for each text)
    # p.charcode("CP852")

    return p


def reset(p: Escpos):
    p.hw("INIT")
    p.magic.encoding = None


def font_test():
    """Print the Czech pangram under each candidate Czech-capable code page,
    so we can see which one this printer's firmware actually renders right."""
    pangram = "příšerně žluťoučký kůň úpěl ďábelské ódy"
    pangram = 'Matfyzák, informatik. ŘŘídí se heslem „vždy připraven", brašnu'
    encodings = ["CP852", "CP1250"]
    reset(p)
    for enc in encodings:
        p.set(bold=True)
        p.text(f"--- {enc} ---\n")
        p.set(bold=False)
        p.charcode(enc)
        p.text(pangram + "\n")
        p.text(pangram.upper() + "\n")
        p.text("\n")
    p.charcode("AUTO")
    p.cut()


def load_svg(path: str, width_px: int) -> Image.Image:
    """Rasterize an SVG to a PIL image at the given pixel width."""
    png = subprocess.check_output(["rsvg-convert", "-w", str(width_px), path])
    img = Image.open(io.BytesIO(png))
    if img.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", img.size, "white")
        bg.paste(img, mask=img.split()[-1])
        img = bg
    return img


def load_photo(path: str, width_px: int) -> Image.Image:
    """Open a raster photo, flatten alpha onto white, resize to given pixel width."""
    img = Image.open(path)
    if img.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", img.size, "white")
        bg.paste(img, mask=img.split()[-1])
        img = bg
    h = round(img.height * width_px / img.width)
    img = img.resize((width_px, h), Image.LANCZOS)
    # Optimizations for the thermal printer
    # 1. grayscale
    img = img.convert("L")
    # 2. stretch dynamic range
    img = ImageOps.autocontrast(img, cutoff=2)
    # 3. gamma lift ~0.7 to brighten midtones
    lut = [min(255, int(255 * (i / 255) ** 0.7)) for i in range(256)]
    img = img.point(lut)
    return img
