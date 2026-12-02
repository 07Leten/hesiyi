"""Download a trial dizi and the FluidR3 koto used as 古筝.

Dizi files are the public CC0 previews from Hypnotriod. Koto is the General MIDI
plucked-zither patch that music software usually plays for this kind of part.
Missing dizi pitches inside the score range are filled from the nearest real file
so a piece does not go silent halfway. Playback itself stays at the original rate.
"""
import json
import subprocess
from pathlib import Path

FFMPEG = Path(r"D:\miniconda3\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v9.0.2.exe")
OUT = Path(r"d:\TEMPS\hesiyi\public\samples")
RAW = Path(r"d:\TEMPS\sample-raw\dizi")
PROXY = "http://127.0.0.1:7892"
KOTO = "https://gleitz.github.io/midi-js-soundfonts/FluidR3_GM/koto-mp3/{name}.mp3"
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def note_name(midi: int) -> str:
    return f"{NAMES[midi % 12]}{(midi // 12) - 1}"


def fetch(url: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["curl.exe", "-fsL", "--proxy", PROXY, "-A", "Mozilla/5.0", "-o", str(dest), url],
        capture_output=True,
    )
    if result.returncode != 0 or not dest.exists() or dest.stat().st_size < 1000:
        dest.unlink(missing_ok=True)
        return False
    return True


def load_pitch(path: Path) -> float:
    raw = subprocess.check_output([
        str(FFMPEG), "-v", "error", "-i", str(path), "-t", "1.5", "-ac", "1", "-ar", "22050", "-f", "f32le", "-",
    ])
    import numpy as np
    audio = np.frombuffer(raw, dtype=np.float32)
    if audio.size < 1000:
        return 0
    start = int(0.08 * 22050)
    frame = audio[start:start + int(0.7 * 22050)]
    frame = frame - frame.mean()
    spec = abs(np.fft.rfft(frame * np.hanning(frame.size)))
    freqs = np.fft.rfftfreq(frame.size, 1 / 22050)
    hps = spec.copy()
    for harmonic in (2, 3):
        trimmed = spec[::harmonic][: hps.size // harmonic]
        hps = hps[: trimmed.size] * trimmed
    band = (freqs[: hps.size] >= 200) & (freqs[: hps.size] <= 4000)
    if not band.any():
        return 0
    hz = float(freqs[int(np.argmax(hps * band))])
    return 69 + 12 * np.log2(hz / 440)


def stretch(src: Path, dest: Path, semitones: int) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    ratio = 2 ** (semitones / 12)
    subprocess.run([
        str(FFMPEG), "-y", "-v", "error", "-i", str(src),
        "-af", f"asetrate=44100*{ratio:.8f},aresample=44100",
        "-codec:a", "libmp3lame", "-q:a", "5", str(dest),
    ], check=True)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    got = []
    for sid in range(384900, 384990):
        url = f"https://cdn.freesound.org/previews/384/{sid}_5093019-hq.mp3"
        dest = RAW / f"{sid}.mp3"
        if dest.exists() and dest.stat().st_size > 1000 or fetch(url, dest):
            got.append(dest)
    print("dizi previews", len(got))
    by_midi = {}
    for path in got:
        midi = load_pitch(path)
        nearest = round(midi)
        cents = (midi - nearest) * 100
        print(f"{path.name}\t{midi:.2f}\t{cents:+.0f}c")
        if abs(cents) <= 35 and 48 <= nearest <= 100:
            by_midi.setdefault(nearest, path)
    dizi_dir = OUT / "dizi"
    dizi_dir.mkdir(parents=True, exist_ok=True)
    # Keep real matches, then fill 50–88 from the nearest real note so whole pieces can play.
    for midi in range(50, 89):
        dest = dizi_dir / f"{midi}.mp3"
        if midi in by_midi:
            dest.write_bytes(by_midi[midi].read_bytes())
            continue
        if not by_midi:
            continue
        source_midi = min(by_midi, key=lambda item: abs(item - midi))
        stretch(by_midi[source_midi], dest, midi - source_midi)
    print("dizi notes", len(list(dizi_dir.glob('*.mp3'))), "measured", sorted(by_midi))

    koto_dir = OUT / "guzheng"
    koto_dir.mkdir(parents=True, exist_ok=True)
    for midi in range(48, 91):
        name = note_name(midi)
        dest = koto_dir / f"{midi}.mp3"
        if not dest.exists() or dest.stat().st_size < 1000:
            ok = fetch(KOTO.format(name=name), dest)
            if not ok:
                print("missing koto", name)
    print("guzheng notes", len(list(koto_dir.glob('*.mp3'))))


if __name__ == "__main__":
    main()
