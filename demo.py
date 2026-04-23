#!/usr/bin/env python3

from escpos.escpos import Escpos

from printer import new_XPC260H, load_photo, reset, load_svg


def demo(
    p: Escpos,
    name: str, title: str, email: str, phone: str, photo_path: str, bio: str
):
    reset(p)  # everything back to defaults

    # Logo centered at 2/3 of printable width
    logo = load_svg("logo.svg", int(576 * 2 / 3))
    p.image(logo, center=True)

    # Bold, double-size, centered name
    p.text("\n")
    p.set(align="center", bold=True, double_width=True, double_height=True)
    p.text(f"{name}\n")
    p.set(normal_textsize=True)
    p.text(f"{title}\n")
    p.text("\n")

    # Photo centered at 2/3 of printable width
    photo = load_photo(photo_path, int(576 * 2 / 3))
    p.image(photo, center=True)
    p.text("\n")

    # Biography, wrapped to profile column width
    p.block_text(bio)
    p.text("\n\n")

    # Contact table, centered as a block
    w1, w2 = 9, 28
    h1 = "═" * (w1 + 2)
    h2 = "═" * (w2 + 2)
    top = f"╔{h1}╦{h2}╗"
    mid = f"╠{h1}╬{h2}╣"
    bot = f"╚{h1}╩{h2}╝"

    p.set(align="center")
    p.text(f"{top}\n")
    p.text(f"║ {'E-mail':<{w1}} ║ {email:<{w2}} ║\n")
    p.text(f"{mid}\n")
    p.text(f"║ {'Telefon':<{w1}} ║ {phone:<{w2}} ║\n")
    p.text(f"{bot}\n")

    # vCard as QR code, centered
    vcard = (
        "BEGIN:VCARD\r\n"
        "VERSION:3.0\r\n"
        f"FN:{name}\r\n"
        f"EMAIL:{email}\r\n"
        f"TEL:{phone}\r\n"
        "END:VCARD\r\n"
    )
    p.qr(vcard, size=6, center=True)

    p.cut()


p = new_XPC260H()

demo(
    p, "Org pilný", "organizátor ŠMF",
    "smf@mff.cuni.cz", "+420123456789", "photos/org.jpg",
    "Matfyzák, organizátor a testovací subjekt pro tento dlouhý text, ve kterém "
    "je i příšerně žluťoučký kůň upící ďábelské ódy. "
    "A aby mu to nebylo líto má tu i začátek Lorem ipsum. Organizuje odnepaměti.",
)
