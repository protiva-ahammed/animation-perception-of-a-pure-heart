"""Reads every line of the story aloud with the free Kokoro voices and saves it as a sound file."""

import json
import subprocess
import urllib.request

import soundfile as sf
from kokoro_onnx import Kokoro

import story

MODELS = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")
RATE = 44100
TRIM = "silenceremove=start_periods=1:start_threshold=-50dB"


def download_models():
    folder = story.BUILD / "models"
    folder.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        if not (folder / name).exists():
            print("Downloading", name, "(only the first time)")
            urllib.request.urlretrieve(MODELS + name, folder / (name + ".part"))
            (folder / (name + ".part")).rename(folder / name)
    return [str(folder / name) for name in FILES]


def record():
    kokoro = Kokoro(*download_models())
    folder = story.BUILD / "voices"
    folder.mkdir(parents=True, exist_ok=True)
    raw, seconds = folder / "raw.wav", {}
    for key, line in story.LINES.items():
        voice, speed, semitones = story.VOICES[line["speaker"]]
        pitch = 2 ** (semitones / 12)
        # Playing a voice faster makes it higher, so a raised voice is first read more slowly.
        speed = speed / pitch if semitones > 0 else speed
        sound, rate = kokoro.create(line["say"], voice=voice, speed=speed, lang="en-gb" if voice[0] == "b" else "en-us")
        sf.write(raw, sound, rate)
        filters = (
            f"asetrate={int(rate * pitch)},aresample={RATE},{TRIM},areverse,{TRIM},areverse,"
            f"loudnorm=I=-18:TP=-2:LRA=7,aresample={RATE}"
        )
        target = folder / f"{key}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", filters, "-ac", "1", target], check=True)
        seconds[key] = sf.info(target).duration
        print(f"  {line['speaker']:10} {seconds[key]:4.1f}s  {line['say']}")
    raw.unlink()
    (folder / "seconds.json").write_text(json.dumps(seconds, indent=1))


if __name__ == "__main__":
    record()
