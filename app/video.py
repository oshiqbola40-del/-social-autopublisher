import asyncio
import subprocess
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.getbbox(candidate)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


async def create_video(title: str, script: str, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = "".join(c for c in title.lower() if c.isalnum() or c in " -_")[:50].strip()
    stem = stem.replace(" ", "-") or "video"

    audio_path = output_dir / f"{stem}.mp3"
    frame_path = output_dir / f"{stem}.png"
    video_path = output_dir / f"{stem}.mp4"

    try:
        communicate = edge_tts.Communicate(script, "uz-UZ-SardorNeural")
        await asyncio.wait_for(communicate.save(str(audio_path)), timeout=20)
    except Exception:
        subprocess.run(
            [
                "espeak-ng",
                "-v", "uz",
                "-s", "150",
                "-w", str(audio_path),
                script,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    width, height = 1080, 1920
    image = Image.new("RGB", (width, height), "#101827")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
    except OSError:
        font = ImageFont.load_default()

    lines = wrap_text(title, font, 900)
    y = 760
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        draw.text(((width - (bbox[2] - bbox[0])) / 2, y), line, font=font, fill="white")
        y += 75
    image.save(frame_path)

    subprocess.run(
        [
            "ffmpeg", "-y", "-loop", "1", "-i", str(frame_path),
            "-i", str(audio_path), "-vf",
            "scale=1080:1920,fade=t=in:st=0:d=0.5,fade=t=out:st=28:d=2",
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac",
            "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", str(video_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return video_path
