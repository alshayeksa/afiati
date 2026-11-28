"""Store images: a caption above each real app screenshot.

App Store (6.9-inch, 1320x2868), from the iPhone screenshots of ios-screenshots.yml:
    python store/render_frames.py store/screenshots/raw
    -> store/screenshots/{ar,en}/*.png
Google Play (1080x2100, inside Play's 2:1 limit), from the Android emulator screenshots, plus the 1024x500 feature graphic and the 512 icon:
    python store/render_frames.py site/shots play
    -> store/screenshots/play/{ar,en}/*.png, store/screenshots/play/feature-{ar,en}.png, store/screenshots/play/icon-512.png
Rendered with Microsoft Edge (headless), so the Arabic text is shaped correctly.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = (ROOT / "worker/public/assets/fonts").as_uri()
ICON = ROOT / "native/ios/Afiati/Assets.xcassets/AppIcon.appiconset/afiati-icon-1024.png"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
# canvas, caption sizes and phone placement per store
LAYOUTS = {
    "ios": dict(w=1320, h=2868, top=150, side=70, h1=96, gap=26, p=56, phone_top=600, phone_w=1080, radius=104, border=14),
    "play": dict(w=1080, h=2100, top=96, side=50, h1=80, gap=18, p=46, phone_top=380, phone_w=780, radius=64, border=10),
}

SCENES = [
    ("home", ("دواؤك في وقته", "تذكير واضح بكل جرعة"), ("Your medicine, on time", "A clear reminder for every dose")),
    ("mom-day", ("أبناؤك يطمئنون عليك", "بموافقتك وبالقدر الذي تختاره"), ("Family knows you're okay", "With your consent, as much as you choose")),
    ("alert", ("طلب المساعدة يصلهم فورًا", "مع موقعك على الخريطة"), ("Help reaches them fast", "With your location on the map")),
    ("help", ("«أنا قادم» تطمئنك", "تعرف أن أحدهم في الطريق"), ("“I'm coming”", "Know that someone is on the way")),
    ("meds", ("أدويتك في مكان واحد", "الجرعات والمواعيد والمخزون"), ("Your medicines in one place", "Doses, times and stock")),
    ("family", ("أنت تختار من يتابعك", "وما يراه كل واحد منهم"), ("You choose who follows you", "And what each of them sees")),
]

PAGE = """<!doctype html><html lang="{lang}" dir="{dir}"><meta charset="utf-8"><style>
@font-face{{font-family:T;font-weight:500;src:url({fonts}/Tajawal-Medium.ttf)}}
@font-face{{font-family:T;font-weight:700;src:url({fonts}/Tajawal-Bold.ttf)}}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}
body{{background:radial-gradient(120% 70% at 50% 0,#0E2C44 0,#04101A 55%,#020507 100%);font-family:T,sans-serif;color:#fff;text-align:center}}
h1{{margin:{top}px {side}px 0;font-size:{h1}px;line-height:1.25;font-weight:700}}
p{{margin:{gap}px {side}px 0;font-size:{p}px;line-height:1.35;font-weight:500;color:#4FB9F0}}
.phone{{position:absolute;left:50%;top:{phone_top}px;width:{phone_w}px;transform:translateX(-50%);border-radius:{radius}px;border:{border}px solid #15232D;
  box-shadow:0 0 0 2px rgba(79,185,240,.25),0 40px 120px rgba(0,0,0,.6),0 0 160px rgba(69,171,226,.18);overflow:hidden;background:#000}}
.phone img{{display:block;width:100%}}
</style><body><h1>{title}</h1><p>{sub}</p><div class="phone"><img src="{shot}"></div></body></html>"""


FEATURE = """<!doctype html><html lang="{lang}" dir="{dir}"><meta charset="utf-8"><style>
@font-face{{font-family:T;font-weight:500;src:url({fonts}/Tajawal-Medium.ttf)}}
@font-face{{font-family:T;font-weight:700;src:url({fonts}/Tajawal-Bold.ttf)}}
html,body{{margin:0;width:1024px;height:500px;overflow:hidden}}
body{{background:radial-gradient(90% 120% at 50% 0,#0E2C44 0,#04101A 60%,#020507 100%);font-family:T,sans-serif;color:#fff}}
.text{{position:absolute;top:0;bottom:0;inset-inline-start:56px;width:480px;display:flex;flex-direction:column;justify-content:center}}
.brand{{display:flex;align-items:center;gap:22px}}
.brand img{{width:104px;height:104px;border-radius:24px;box-shadow:0 0 50px rgba(69,171,226,.35)}}
.brand b{{font-size:76px;font-weight:700;line-height:1.2}}
h1{{margin:30px 0 0;font-size:42px;line-height:1.3;font-weight:700}}
p{{margin:10px 0 0;font-size:27px;line-height:1.4;font-weight:500;color:#4FB9F0}}
.phone{{position:absolute;top:56px;width:300px;border-radius:30px;border:6px solid #15232D;overflow:hidden;background:#000;
  box-shadow:0 0 0 1px rgba(79,185,240,.25),0 20px 60px rgba(0,0,0,.6),0 0 90px rgba(69,171,226,.2)}}
.phone img{{display:block;width:100%}}
.a{{inset-inline-end:48px}} .b{{inset-inline-end:226px;top:120px;opacity:.55;transform:scale(.86)}}
</style><body><div class="phone b"><img src="{shot2}"></div><div class="phone a"><img src="{shot1}"></div>
<div class="text"><div class="brand"><img src="{icon}"><b>{name}</b></div><h1>{title}</h1><p>{sub}</p></div></body></html>"""

FEATURE_TEXT = {
    "ar": ("عافيتي", "دواؤك في وقته", "وعائلتك مطمئنة عليك"),
    "en": ("Afiati", "Your medicine, on time", "And a family that knows you're okay"),
}


def shoot(page: Path, target: Path, w: int, h: int):
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--force-device-scale-factor=1", f"--window-size={w},{h}", f"--screenshot={target}", page.as_uri()],
                   check=True, capture_output=True)
    print("written", target.relative_to(ROOT))


def main(source: Path, store: str = "ios"):
    layout = LAYOUTS[store]
    base = ROOT / "store" / "screenshots" / ("play" if store == "play" else "")
    if store == "play":
        from PIL import Image
        base.mkdir(parents=True, exist_ok=True)
        Image.open(ICON).convert("RGBA").resize((512, 512), Image.LANCZOS).save(base / "icon-512.png", optimize=True)
    with tempfile.TemporaryDirectory() as tmp:
        for lang in ("ar", "en"):
            out = base / lang
            out.mkdir(parents=True, exist_ok=True)
            direction = "rtl" if lang == "ar" else "ltr"
            for index, (name, ar, en) in enumerate(SCENES, start=1):
                shot = source / f"{name}-{lang}.png"
                if not shot.exists():
                    print("missing", shot)
                    continue
                title, sub = ar if lang == "ar" else en
                page = Path(tmp) / f"{name}-{lang}.html"
                page.write_text(PAGE.format(lang=lang, dir=direction, fonts=FONTS, title=title, sub=sub,
                                            shot=shot.resolve().as_uri(), **layout), encoding="utf-8")
                shoot(page, out / f"{index:02d}-{name}.png", layout["w"], layout["h"])
            if store == "play":
                name, title, sub = FEATURE_TEXT[lang]
                page = Path(tmp) / f"feature-{lang}.html"
                page.write_text(FEATURE.format(lang=lang, dir=direction, fonts=FONTS, name=name, title=title, sub=sub,
                                               icon=ICON.as_uri(),
                                               shot1=(source / f"home-{lang}.png").resolve().as_uri(),
                                               shot2=(source / f"alert-{lang}.png").resolve().as_uri()), encoding="utf-8")
                shoot(page, base / f"feature-{lang}.png", 1024, 500)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "ios")
