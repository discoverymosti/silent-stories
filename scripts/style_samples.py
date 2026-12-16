"""Draw the same two story moments in several looks, so a look for the channel can be chosen by eye.
Writes style-samples/<look>-<n>.jpg and style-samples/sheet.jpg (all looks side by side, labelled)."""
import os
import sys
from pathlib import Path

os.environ.setdefault("CHANNEL", "main")
sys.path.insert(0, str(Path(__file__).parent))
import pipeline as p  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

LOOKS = {
    "realistic": "cinematic film still, 35mm lens, soft natural light, shallow depth of field, gentle film grain",
    "miniature": "Indian miniature painting in the Rajasthani style, fine detailed brushwork, flat jewel-tone colours, "
                 "ornate patterned border, gold accents, stylised figures with expressive eyes, painted on aged paper",
    "calendar": "vintage Indian calendar-art print from the 1950s, rich oil-painted realism with soft glowing light, "
                "deep reds, golds and blues, warm idealised faces, printed paper texture",
    "poster": "hand-painted 1970s Indian cinema hoarding, bold visible brushstrokes, dramatic lighting, vivid "
              "saturated colours, larger-than-life expressions, poster paint on canvas",
    "madhubani": "Madhubani folk painting, bold black ink outlines filled with bright natural colours, every surface "
                 "patterned with fine lines, leaves and flowers, flat figures with large eyes",
    "puppet": "colourful Indian leather shadow puppets, translucent painted leather figures with punched hole patterns "
              "glowing against a warm lit cloth screen, jointed limbs, folk theatre",
    "clay": "handmade clay stop-motion miniature, sculpted clay figures with fingerprint texture, tiny handcrafted "
            "Indian street set, soft studio light, shallow depth of field",
}
MOMENTS = [
    "An old cycle-rickshaw puller in a torn raincoat stands in pouring rain on a Lucknow street, torn between a "
    "rich businessman waving cash and a worried schoolgirl in uniform clutching her exam board",
    "Close-up of a tense middle-aged train driver in the cab of a night train, both hands gripping the brake "
    "lever, a storm and a broken red signal light ahead through the rain-streaked window",
]
out = Path("style-samples")
out.mkdir(exist_ok=True)
tiles = []
for look, style in LOOKS.items():
    row = []
    for n, moment in enumerate(MOMENTS):
        dest = out / f"{look}-{n + 1}.png"
        prompt = f"{style[0].upper() + style[1:]}. {moment}. Vertical 9:16 frame. {p.NO_TEXT}"
        ok = p.gen_image_cloudflare(prompt, dest, 4242 + n)
        print(f"{look} {n + 1}: {'ok' if ok else 'FAILED'}")
        if ok:
            im = Image.open(dest).convert("RGB")
            im.thumbnail((432, 756))
            im.save(dest.with_suffix(".jpg"), quality=86)
            dest.unlink()
            row.append(im)
    tiles.append((look, row))
W, H, pad, label = 432, 756, 8, 44
sheet = Image.new("RGB", (len(tiles) * (W + pad) + pad, 2 * (H + pad) + pad + label), "white")
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except OSError:
    font = ImageFont.load_default()
for c, (look, row) in enumerate(tiles):
    x = pad + c * (W + pad)
    draw.text((x + 10, 6), look, fill="black", font=font)
    for r, im in enumerate(row):
        sheet.paste(im, (x, label + pad + r * (H + pad)))
sheet.save(out / "sheet.jpg", quality=82)
