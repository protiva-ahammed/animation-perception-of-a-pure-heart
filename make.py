"""Makes the film.

python make.py                     make everything
python make.py --scene date_shop   draw one scene again and rebuild the film
python make.py --picture at_home 10   save one picture (scene name, seconds)
python make.py --new-voices        record the voices again after changing the words
"""

import argparse
import os
import subprocess
import sys

import story

BUILD = story.BUILD
NAMES = [scene["name"] for scene in story.SCENES]
FILM = BUILD / "perception-of-a-pure-heart.mp4"


def draw_scene(name):
    import cv2

    from drawing import FPS, H, W
    from scenes import frame

    cv2.setNumThreads(1)
    i = NAMES.index(name)
    unfinished = BUILD / f"{name}.part.mp4"
    command = f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p"
    ffmpeg = subprocess.Popen(command.split() + [str(unfinished)], stdin=subprocess.PIPE)
    for n in range(story.SCENES[i]["seconds"] * FPS):
        ffmpeg.stdin.write(frame(i, n / FPS).tobytes())
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise SystemExit(f"ffmpeg could not save the scene {name}")
    unfinished.replace(BUILD / f"{name}.mp4")
    print("  drawn:", name, flush=True)


def draw_scenes(names, jobs):
    """Each scene is drawn by its own Python program, a few at a time."""
    waiting, running = sorted(names, key=lambda n: -story.SCENES[NAMES.index(n)]["seconds"]), []
    while waiting or running:
        while waiting and len(running) < jobs:
            running.append(subprocess.Popen([sys.executable, __file__, "--draw", waiting.pop(0)]))
        if running.pop(0).wait():
            for other in running:
                other.terminate()
            raise SystemExit("A scene could not be drawn.")


def join():
    parts = BUILD / "scenes.txt"
    parts.write_text("".join(f"file '{name}.mp4'\n" for name in NAMES))
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "concat",
        "-i",
        parts,
        "-i",
        BUILD / "sound.wav",
        "-map",
        "0:v",
        "-map",
        "1:a",
    ]
    subprocess.run(
        command + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", FILM], check=True
    )
    print("Your film:", FILM)


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--scene", choices=NAMES, action="append", help="draw only this scene again")
    options.add_argument("--picture", nargs=2, metavar=("SCENE", "SECONDS"), help="save one picture")
    options.add_argument("--new-voices", action="store_true", help="record the voices again")
    options.add_argument("--jobs", type=int, default=os.cpu_count() or 2, help="scenes to draw at the same time")
    options.add_argument("--draw", choices=NAMES, help=argparse.SUPPRESS)
    args = options.parse_args()
    BUILD.mkdir(exist_ok=True)

    if args.draw:
        return draw_scene(args.draw)
    if args.new_voices or not (BUILD / "voices" / "seconds.json").exists():
        import voices

        print("Recording the voices")
        voices.record()
    if args.picture:
        import cv2

        from scenes import frame

        name, seconds = args.picture
        target = BUILD / f"{name}-{seconds}.png"
        cv2.imwrite(str(target), frame(NAMES.index(name), float(seconds))[:, :, ::-1])
        return print("Saved", target)

    import sound

    print("Making the sound")
    sound.make()
    if args.scene:
        names = set(args.scene) | {n for n in NAMES if not (BUILD / f"{n}.mp4").exists()}
    else:
        names = NAMES
    print("Drawing", len(names), "scene(s)")
    draw_scenes(names, max(1, args.jobs))
    join()


if __name__ == "__main__":
    main()
