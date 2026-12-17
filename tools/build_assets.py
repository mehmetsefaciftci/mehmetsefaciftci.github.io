"""Build the site's images and font from the official game sources.

Sources are read only. Run from anywhere:
    python tools/build_assets.py
Outputs go to assets/img, assets/og and assets/fonts.
"""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFilter

SITE = Path(__file__).resolve().parents[1]
TF = Path(r"C:/unity-projeler/TrunkFit3D")
SB = Path(r"C:/unity-projeler/FootballPrototype/FootballPrototype")
IMG = SITE / "assets" / "img"
OG = SITE / "assets" / "og"
FONTS = SITE / "assets" / "fonts"
for d in (IMG, OG, FONTS):
    d.mkdir(parents=True, exist_ok=True)


def webp(im, name, width=None, q=82):
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(IMG / f"{name}.webp", "WEBP", quality=q, method=6)
    return im.size


sizes = {}

# BSM logo: recomposite the official splash layers (plate + B, S, M) at 2x, as the game does.
splash = TF / "Assets/TrunkFit/Art/UI/Boot/Resources/Splash"
lay = json.loads((TF / "ArtSource/UI/Studio/splash_layout.json").read_text())
plate = Image.open(splash / "splash_plate.png").convert("RGBA")
logo = Image.new("RGBA", plate.size, (0, 0, 0, 0))
logo.alpha_composite(plate)
px, py, pw, ph = lay["plate"]["x"], lay["plate"]["y"], lay["plate"]["w"], lay["plate"]["h"]
sx = plate.width / pw
for k in "BSM":
    letter = Image.open(splash / f"splash_{k}.png").convert("RGBA")
    cx = (lay[k]["x"] - px + pw / 2) * sx
    cy = (lay[k]["y"] - py + ph / 2) * sx
    logo.alpha_composite(letter, (round(cx - letter.width / 2), round(cy - letter.height / 2)))
logo = logo.crop(logo.getbbox())
sizes["bsm-logo"] = webp(logo, "bsm-logo", 480, 90)
logo.resize((240, round(logo.height * 240 / logo.width)), Image.LANCZOS).save(IMG / "bsm-logo.png", optimize=True)

# Favicon from the logo plate (square crop of the official mark on its brand background).
bg = Image.open(splash / "splash_bg.png").convert("RGB")
fav = Image.new("RGB", (512, 512), bg.getpixel((369, 900)))
small = logo.copy()
small.thumbnail((470, 470), Image.LANCZOS)
fav.paste(small, ((512 - small.width) // 2, (512 - small.height) // 2), small)
fav.resize((180, 180), Image.LANCZOS).save(SITE / "apple-touch-icon.png", optimize=True)
fav.resize((64, 64), Image.LANCZOS).save(SITE / "favicon.png", optimize=True)

# App icons (unchanged, only resized).
tf_icon = Image.open(TF / "Assets/TrunkFit/Art/AppIcon/AppIcon_1024.png").convert("RGB")
sb_icon = Image.open(SB / "Assets/_Game/Art/AppIcon/AppIcon.png").convert("RGB")
webp(tf_icon, "trunkfit-icon", 360, 86)
webp(sb_icon, "streetball-icon", 360, 86)

# TrunkFit logo: the game's main-menu logo; the cut-off strip at the bottom edge is left out.
tf_logo = Image.open(TF / "Assets/TrunkFit/Art/UI/MainMenu/L1_Logo.png").convert("RGBA")
tf_logo = tf_logo.crop((0, 0, tf_logo.width, 752))
sizes["trunkfit-logo"] = webp(tf_logo, "trunkfit-logo", 720, 88)

# TrunkFit loading screen: in-game capture of the approved loading screen (orange hatchback, 2026-12-16),
# and gameplay captures (1080x2340 review renders).
LOADING = TF / "Logs/review/loading/loading_phone_19.5x9.png"
webp(Image.open(LOADING).convert("RGB"), "trunkfit-loading", 640, 80)
review = TF / "Logs/review"
shots = {
    "tf-sedan-play": "sedan_deck/L23_back_row0.png",
    "tf-van-packed": "van_top/L44_1_top.png",
    "tf-map": "energy/en_1_full.png",
    "tf-map-winter": "level_transition_51/005.png",
    "tf-garage": "garage/garage_1080x2340.png",
}
for name, rel in shots.items():
    webp(Image.open(review / rel).convert("RGB"), name, 540, 80)

# Streetball store screens (landscape gameplay).
sb_screens = {
    "sb-neighbourhood": "Docs/store/screens/01_mahalle.png",
    "sb-favela": "Docs/store/screens/02_favela.png",
    "sb-underpass": "Docs/store/screens/03_kopru.png",
    "sb-schoolyard": "Docs/store/screens/04_okul.png",
}
for name, rel in sb_screens.items():
    webp(Image.open(SB / rel).convert("RGB"), name, 1200, 80)


# Open Graph images, 1200x630, composed from the same official art.
def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(m)
    return out


def shadow_paste(canvas, im, xy, r=40, blur=28, off=16):
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    box = Image.new("RGBA", im.size, (10, 4, 40, 150))
    sh.paste(box, (xy[0], xy[1] + off), im)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    canvas.alpha_composite(im, xy)


def og_base():
    base = bg.resize((1200, round(1600 * 1200 / 738)), Image.LANCZOS)
    top = (base.height - 630) // 2
    return base.crop((0, top, 1200, top + 630)).convert("RGBA")


c = og_base()
lg = logo.copy(); lg.thumbnail((520, 300), Image.LANCZOS)
c.alpha_composite(lg, (80, (630 - lg.height) // 2))
for i, ic in enumerate((tf_icon, sb_icon)):
    t = rounded(ic.resize((250, 250), Image.LANCZOS), 56)
    shadow_paste(c, t, (650 + i * 280, 190))
c.convert("RGB").save(OG / "bsm-home.jpg", quality=86)

c = og_base()
art = Image.open(LOADING).convert("RGB")
art = art.resize((520, round(art.height * 520 / art.width)), Image.LANCZOS).crop((0, 280, 520, 830))
shadow_paste(c, rounded(art, 36), (620, 40))
tl = tf_logo.copy(); tl.thumbnail((520, 300), Image.LANCZOS)
c.alpha_composite(tl, (60, (630 - tl.height) // 2))
c.convert("RGB").save(OG / "trunkfit.jpg", quality=86)

c = Image.open(SB / sb_screens["sb-favela"]).convert("RGB").resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652)).convert("RGBA")
veil = Image.new("RGBA", c.size, (12, 8, 40, 0))
vd = ImageDraw.Draw(veil)
for x in range(700):
    vd.line([(x, 0), (x, 630)], fill=(12, 8, 40, int(210 * (1 - x / 700))))
c.alpha_composite(veil)
shadow_paste(c, rounded(sb_icon.resize((300, 300), Image.LANCZOS), 66), (90, 165))
c.convert("RGB").save(OG / "streetball.jpg", quality=86)

# Font: Fredoka Bold with Turkish glyphs (SIL OFL 1.1), subset to Latin + Turkish as WOFF.
from fontTools import subset
opts = subset.Options()
opts.flavor = "woff"
opts.layout_features = ["kern", "liga"]
# Fredoka-Bold lacks Ğ ğ İ Ş ş; the game's Fredoka-TR-Bold supplies exactly those (used via unicode-range).
for src, out in (("Fredoka-Bold.ttf", "fredoka-bold.woff"), ("Fredoka-TR-Bold.ttf", "fredoka-bold-tr.woff")):
    font = subset.load_font(str(TF / "Assets/TrunkFit/Art/Fonts" / src), opts)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2192, 0x2190])
    sub.subset(font)
    subset.save_font(font, str(FONTS / out), opts)
(FONTS / "Fredoka-OFL.txt").write_text((TF / "Assets/TrunkFit/Art/Fonts/Fredoka-OFL.txt").read_text(encoding="utf-8"), encoding="utf-8")

print(sizes)
