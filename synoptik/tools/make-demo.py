"""Generate the bundled silent replay fixture from synthetic panels (Pillow + ffmpeg)."""

from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 640, 360
OUTPUT = Path(__file__).resolve().parents[1] / "app/src/main/res/raw/manual_demo.mp4"
SCREENS = (
    ([(89, 79), (211, 61), (224, 259), (77, 273)], "#83e5bb", (108, 128), "LCD A"),
    ([(352, 136), (562, 158), (537, 251), (332, 233)], "#ffd18a", (380, 172), "LCD B"),
)


def make_frame(index):
    image = Image.new("RGB", (WIDTH, HEIGHT), "#182128")
    draw = ImageDraw.Draw(image)
    for x in range(0, WIDTH, 24):
        draw.line((x, 0, x, HEIGHT), fill="#202c34")
    for y in range(0, HEIGHT, 24):
        draw.line((0, y, WIDTH, y), fill="#202c34")
    title = ImageFont.load_default(size=20)
    counter = ImageFont.load_default(size=26)
    for corners, color, (x, y), label in SCREENS:
        draw.polygon(corners, fill="#080d11", outline=color, width=3)
        draw.text((x, y), label, font=title, fill=color)
        draw.text((x, y + 23), f"{index // 5:02d}.{index % 5}", font=counter, fill=color)
    return image.tobytes()


def main():
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}",
        "-framerate", "5", "-i", "-", "-an", "-c:v", "libx264",
        "-g", "5", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUTPUT),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        with encoder.stdin as stream:
            for index in range(40):
                stream.write(make_frame(index))
        if encoder.wait() != 0:
            raise SystemExit(encoder.returncode)


if __name__ == "__main__":
    main()
