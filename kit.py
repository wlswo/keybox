"""소개 화면의 재료를 앱 저장소에서 가져온다: 글꼴 조각, 서비스 로고, 앱 시연 영상.

- 글꼴: 앱에 든 Pretendard에서 사이트에 쓰인 글자만 남긴다. 외부 글꼴 서버를 부르지 않는다. hb-subset(harfbuzz)이 필요하다.
- 로고: 앱에 내장된 것(BrandLogos는 윤곽, SiteLogos는 그림)을 그대로 쓴다.
- 영상: Store/preview/make.sh로 녹화한 앱 화면을 이어 붙인다. ffmpeg가 필요하다.
"""
import importlib.util
import io
import json
import pathlib
import struct
import subprocess
import tempfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent
APP = ROOT.parent / "keybox"
LOGOS = APP / "Keybox/Resources/BrandLogos"
HANGUL = [(0x1100, 0x11FF), (0x3130, 0x318F), (0xAC00, 0xD7A3)]


# MARK: 글꼴

def woff(font):
    """OpenType → WOFF 1.0. 표마다 zlib으로 줄인다."""
    count = struct.unpack(">H", font[4:6])[0]
    tables = [struct.unpack(">4sLLL", font[12 + 16 * i:28 + 16 * i]) for i in range(count)]
    head, body, offset = b"", b"", 44 + 20 * count
    size = 12 + 16 * count
    for tag, checksum, start, length in tables:
        data = font[start:start + length]
        packed = zlib.compress(data, 9)
        packed = packed if len(packed) < length else data
        head += struct.pack(">4sLLLL", tag, offset + len(body), len(packed), length, checksum)
        body += packed + b"\0" * (-len(packed) % 4)
        size += length + (-length % 4)
    return struct.pack(">4s4sLHHLHHLLLLL", b"wOFF", font[:4], offset + len(body), count, 0, size, 1, 0, 0, 0, 0, 0, 0) + head + body


def fonts(text):
    """쓰인 글자만 남긴 글꼴. 한글은 따로 떼어, 한글이 없는 페이지에서는 받지 않게 한다."""
    korean = {c for c in text if any(low <= ord(c) <= high for low, high in HANGUL)}
    latin = {c for c in text if ord(c) < 0x2E80} | {chr(c) for c in range(0x20, 0x7F)}
    out = ROOT / "assets" / "fonts"
    out.mkdir(exist_ok=True)
    for name, weight in (("Regular", 400), ("SemiBold", 600)):
        for part, letters in (("ko", korean), ("latin", latin)):
            with tempfile.TemporaryDirectory() as tmp:
                source, target = pathlib.Path(tmp, "text"), pathlib.Path(tmp, "font")
                source.write_text("".join(sorted(letters)), encoding="utf-8")
                subprocess.run(["hb-subset", APP / f"Keybox/Resources/Fonts/Pretendard-{name}.otf", f"--text-file={source}", f"--output-file={target}", "--no-hinting", "--name-IDs=0,13,14"], check=True)
                (out / f"{part}-{weight}.woff").write_bytes(woff(target.read_bytes()))


# MARK: 로고

_brands = json.loads((LOGOS / "BrandLogos.json").read_text())
_sites = json.loads((LOGOS / "SiteLogos.json").read_text())


def outline(slug):
    """내장 로고의 윤곽을 SVG 경로로 푼다(BrandLogoPath.swift와 같은 형식). (경로, 색)"""
    index = _brands["slugs"].index(slug)
    start = _brands["offsets"][index]
    data, scale, at, path = (LOGOS / "BrandLogos.bin").read_bytes()[start:start + _brands["lengths"][index]], _brands["scale"], 0, []

    def delta():
        nonlocal at
        raw = shift = 0
        while True:
            byte = data[at]
            at += 1
            raw |= (byte & 0x7F) << shift
            if not byte & 0x80:
                return (raw >> 1) ^ -(raw & 1)
            shift += 7

    show = lambda *values: " ".join(f"{value / scale:.3f}".rstrip("0").rstrip(".") for value in values)
    while at < len(data):
        operation = data[at]
        at += 1
        letter = "mlczhv"[operation]
        path.append(letter if letter == "z" else letter + show(*(delta() for _ in range({"m": 2, "l": 2, "c": 6, "h": 1, "v": 1}[letter]))))
    return "".join(path), f"#{_brands['colors'][index]:06X}"


def picture(host):
    """내장 로고 그림을 assets/logos에 두고 파일 이름을 돌려준다."""
    from PIL import Image
    index = _sites["hosts"][host]
    start = _sites["offsets"][index]
    image = Image.open(io.BytesIO((LOGOS / "SiteLogos.bin").read_bytes()[start:start + _sites["lengths"][index]]))
    out = ROOT / "assets" / "logos"
    out.mkdir(exist_ok=True)
    name = host.replace(".", "-") + ".webp"
    image.convert("RGBA").save(out / name, quality=90)
    return name


# MARK: 시연 영상

SCENES = ("unlock", "add", "generator", "audit")
SIZE, FPS, SPEED, FADE = (600, 1304), 30, 1.2, 0.35


def tour(lang):
    """녹화한 네 장면을 이어 assets/tour-<언어>.mp4와 첫 그림을 만들고, 장면이 바뀌는 때(초)를 돌려준다."""
    spec = importlib.util.spec_from_file_location("edit", APP / "Store/preview/edit.py")
    edit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(edit)
    spans = edit.cuts(APP / "Store/preview/raw" / lang)
    target = ROOT / "assets" / f"tour-{lang}.mp4"
    inputs, chain, marks, total = [], [], [0], 0
    for n, name in enumerate(SCENES):
        movie, begin, end = spans[name]
        length = round((end - begin) / SPEED * FPS) / FPS
        inputs += ["-i", movie]
        chain.append(f"[{n}:v]fps={FPS},trim=start={begin:.3f},setpts=(PTS-STARTPTS)/{SPEED},fps={FPS},trim=duration={length:.3f},setpts=PTS-STARTPTS,scale={SIZE[0]}:{SIZE[1]}:flags=lanczos,setsar=1,settb=1/{FPS}[s{n}]")
        if n:
            chain.append(f"[{'s0' if n == 1 else f'x{n - 1}'}][s{n}]xfade=transition=fade:duration={FADE}:offset={total - FADE:.3f}[x{n}]")
            marks.append(round(total - FADE / 2, 2))
            total -= FADE
        total += length
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(chain) + f";[x{len(SCENES) - 1}]format=yuv420p[v]", "-map", "[v]", "-an", "-t", f"{total:.3f}",
                    "-c:v", "libx264", "-preset", "slower", "-crf", "25", "-profile:v", "high", "-tag:v", "avc1", "-movflags", "+faststart", target], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{marks[1] - 0.6:.2f}", "-i", target, "-frames:v", "1", "-q:v", "4", ROOT / "assets" / f"tour-{lang}.jpg"], check=True)
    print(f"{target.name} {total:.1f}초 {target.stat().st_size / 1e6:.2f}MB, 장면 {marks}")
    return marks
