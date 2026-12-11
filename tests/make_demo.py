"""정적 캡처로 데모 영상 만들기 — 실제 브라우저 화면 캡처 + 자막 (생성형 영상 아님)."""
import pathlib, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path("/workspace/work/silent-record")
OUT = ROOT / "demo"; OUT.mkdir(exist_ok=True)
SRC = pathlib.Path("/workspace/browser")
W, H = 1280, 720
FOOT = 96

shots = [
    ("sr-01-intro-2026-12-12-021229.png",
     "무음기록 (Silent Record) — an incident log you can leave without explaining it to anyone.", 9),
    ("sr-02-form-2026-12-12-021258.png",
     "Four taps: when (defaults to now), where (as much as you remember), what happened, who saw. One optional line.", 11),
    ("sr-03-list-2026-12-12-021433.png",
     "Each entry is sealed with SHA-256, and the seal carries the previous entry's fingerprint.", 10),
    ("sr-04-verified-2026-12-12-021449.png",
     "Verify: every seal is recomputed. Intact means the entries match the values that were sealed.", 10),
    ("sr-05-report-2026-12-12-021454.png",
     "Statement of record: printable, one row per entry, with the verification result and the head fingerprint.", 11),
]

F_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
F_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

frames = []
for idx, (name, cap, secs) in enumerate(shots):
    img = Image.open(SRC / name).convert("RGB")
    # 원본 비율 유지하며 위쪽 정렬 크롭
    scale = W / img.width
    img = img.resize((W, int(img.height * scale)))
    canvas = Image.new("RGB", (W, H), (13, 16, 23))
    crop_h = min(img.height, H - FOOT)
    canvas.paste(img.crop((0, 0, W, crop_h)), (0, 0))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, H - FOOT, W, H], fill=(8, 13, 23))
    d.rectangle([0, H - FOOT, W, H - FOOT + 5], fill=(127, 209, 200))
    f = ImageFont.truetype(F_B, 25)
    lines = textwrap.wrap(cap, width=68)[:2]
    y = H - FOOT + 20
    for ln in lines:
        d.text((36, y), ln, font=f, fill=(234, 242, 255)); y += 31
    d.text((W - 92, H - 34), f"{idx+1:02d}/{len(shots)}", font=ImageFont.truetype(F_R, 19), fill=(147, 166, 196))
    p = OUT / f"f{idx:02d}.png"
    canvas.save(p)
    frames.append((p, secs))

# 마지막 카드
card = Image.new("RGB", (W, H), (13, 16, 23))
d = ImageDraw.Draw(card)
d.text((80, 250), "무음기록  Silent Record", font=ImageFont.truetype(F_B, 62), fill=(234, 242, 255))
d.text((84, 350), "One HTML file. No account, no server, no request.", font=ImageFont.truetype(F_R, 27), fill=(159, 176, 198))
d.text((84, 396), "hadangs516.github.io/silent-record", font=ImageFont.truetype(F_R, 27), fill=(127, 209, 200))
d.text((84, 442), "github.com/hadangs516/silent-record", font=ImageFont.truetype(F_R, 27), fill=(127, 209, 200))
p = OUT / "f99.png"; card.save(p); frames.append((p, 8))

# concat
lst = OUT / "list.txt"
with open(lst, "w") as fh:
    for p, secs in frames:
        fh.write(f"file '{p}'\nduration {secs}\n")
    fh.write(f"file '{frames[-1][0]}'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-vf", "fps=24,format=yuv420p", "-c:v", "libx264", "-crf", "23", "-preset", "medium",
                str(OUT / "silent-record-demo.mp4")], check=True)
print("done", (OUT / "silent-record-demo.mp4").stat().st_size)
