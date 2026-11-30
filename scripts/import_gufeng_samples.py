"""把音高准确、能连成一段音列的古风素材转成网页用的 mp3。不改变音高。"""
import subprocess
from pathlib import Path

FFMPEG = Path(r"D:\miniconda3\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe")
ROOT = Path(r"D:\古风音乐素材")
OUT = Path(r"d:\TEMPS\hesiyi\public\samples")

CHOIR = {
    58: "c2-11.wav", 59: "c2-12.wav", 60: "c3-1.wav", 61: "c3-2.wav",
    62: "c2-3.wav", 63: "c2-4.wav", 64: "c2-5.wav", 65: "c2-6.wav",
    66: "c2-7.wav", 67: "c2-8.wav", 68: "c2-9.wav", 69: "c2-10.wav",
}
PAD = {
    55: "EF20-[4].wav", 56: "EF21-[4].wav", 57: "EF22-[4].wav", 58: "EF47-[4].wav",
    59: "EF48-[4].wav", 60: "EF37-[4].wav", 61: "EF50-[4].wav", 62: "EF39-[6].wav",
    63: "EF52-[4].wav", 64: "EF41-[4].wav", 65: "EF42-[4].wav", 66: "EF43-[4].wav",
    67: "EF56-[4].wav", 68: "EF57-[4].wav", 69: "EF46-[5].wav",
}
HITS = [
    ("bangzi", ROOT / "Sound Samples" / "bangzi.wav", 0.7, 0.42),
    ("paigu", ROOT / "DaJI_3 Samples" / "Pai Gu.wav", 1.15, 0.75),
    ("muyu", ROOT / "FXQuality" / "muyu-fx1.wav", 0.48, 0.28),
    ("dagu", ROOT / "DaJI_1 Samples" / "c2.wav", 1.7, 1.15),
]


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, capture_output=True)


def tone(src: Path, dest: Path, boost: str | None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    filters = []
    if boost:
        filters.append(f"volume={boost}")
        filters.append("alimiter=limit=0.85")
    cmd = [str(FFMPEG), "-y", "-v", "error", "-i", str(src)]
    if filters:
        cmd += ["-af", ",".join(filters)]
    cmd += ["-codec:a", "libmp3lame", "-q:a", "5", str(dest)]
    run(cmd)


def hit(src: Path, dest: Path, length: float, fade_at: float) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fade = max(0.05, length - fade_at)
    cmd = [
        str(FFMPEG), "-y", "-v", "error", "-i", str(src),
        "-t", str(length),
        "-af", f"afade=t=out:st={fade_at}:d={fade}",
        "-codec:a", "libmp3lame", "-q:a", "5", str(dest),
    ]
    run(cmd)


def main() -> None:
    choir = ROOT / "Ahhsome Choir Samples"
    pad = ROOT / "PAD Samples"
    for midi, name in CHOIR.items():
        tone(choir / name, OUT / "choir" / f"{midi}.mp3", None)
    for midi, name in PAD.items():
        tone(pad / name, OUT / "pad" / f"{midi}.mp3", "14dB")
    for folder, src, length, fade_at in HITS:
        hit(src, OUT / folder / "hit.mp3", length, fade_at)
    print("wrote", len(CHOIR) + len(PAD) + len(HITS))


if __name__ == "__main__":
    main()
