# Perception of a Pure Heart

**A story by Protiva Ahammed**

A short animated story (2 min 12 s) about our heart. It sees according to its light. If the heart is pure, the world is clear and we can see it as it is. If it is rusted by sins and wrongdoings, it darkens our perception and makes everything dark. As the Almighty says, it is not the eyes that are blind; it is the heart that is blind.

A little boy's pure heart sees the Kaaba as so majestic that it touches the heavens, and he is amazed by its majesty. But a simple wrongdoing, eating a date picked up from a shop floor without telling the owner, made it unlawful. It dimmed the light of his heart. The Kaaba is always majestic, as if it is touching the heavens. But with a rusted heart, the boy could not see it anymore; the bazaar, the surroundings, and the matters of the world became so loud in his darkened heart that he could no longer see it.

Therefore, guard your heart for Allah, because He gives it to us as a responsibility. Even simple things or ignorance can rust it, and this gradually corrupts us. It ends up limiting our vision. So return to our Creator, the Most Merciful, in haste, while we still have time.

Every picture and sound in the film is made by Python code. There are no drawings, photos or recordings.

| | |
|---|---|
| ![The bazaar at sunrise](preview/opening.jpg) | ![The Kaaba reaches the sky](preview/kaaba_rises.jpg) |
| ![The noisy bazaar](preview/noisy_bazaar.jpg) | ![At home](preview/at_home.jpg) |

**[Watch the film on YouTube](https://youtu.be/I0dEkbOunQg)**. 


# How it works

> In this film, a pure heart is a number in the code, and it changes how the whole world is drawn.

Think of a flipbook. The code draws 30 pictures for every second, 3,960 in total, and joins them into a video.

1. **`story.py`** holds the words, the speakers and the time each line starts.
2. **`voices.py`** gives each line to a free AI voice program (Kokoro), saves the sound and measures its length. The boy's voice is an adult voice made higher.
3. **`drawing.py`**, **`characters.py`** and **`world.py`** draw everything from simple shapes. A shadow under each shape and a paper grain on top give the paper-cut look.
4. **`scenes.py`** answers one question: "What does this scene look like at this second?"
5. **`sound.py`** calculates the wind, birds, footsteps, crowd and chimes with math, then lowers them while someone speaks.
6. **`make.py`** runs all of this and uses ffmpeg to join the pictures and sound.

## What is special in the code

- **One number controls the vision.** In `world.py`, a number called `k` goes from 0 to 1. As it rises, the bazaar shrinks, the Kaaba grows and the sky changes, all in step. At 0 the boy sees an ordinary view, and at 1 the Kaaba reaches the sky.
- **One number controls the heart.** `rust` also goes from 0 to 1. It changes the heart's color, spots, glow and beat, and even how low the boy's head hangs.
- **The message is in the code.** Sin and correction are numbers that change what we see, so the idea of perception is part of how the film is built.
- **The voices set the timing.** Captions stay up for as long as the voice speaks, and the speaker's head moves gently at the same time.
- **Any moment can be drawn alone.** A picture depends only on its scene and time, so one scene can be fixed without redoing the rest.
## Make the film yourself

You need:

- Python 3.10 or newer
- [ffmpeg](https://ffmpeg.org/download.html)
- the free font [Lora](https://fonts.google.com/specimen/Lora), installed on your computer (without it, another font is used)
- the cairo graphics library: `brew install cairo` on Mac, `sudo apt install libcairo2` on Ubuntu. On Windows, see the [cairocffi guide](https://doc.courtbouillon.org/cairocffi/stable/overview.html).

Then:

```
pip install -r requirements.txt
python make.py
```

The film is saved as `build/perception-of-a-pure-heart.mp4` (1920 x 1080). The first run also downloads the voice files, about 350 MB.

## Change something

| To do this | Edit or run |
|---|---|
| Change the words, voices or timing | `story.py`, then `python make.py --new-voices` |
| Draw one scene again | `python make.py --scene date_shop` |
| Look at one picture quickly | `python make.py --picture at_home 10` |

Scenes: `opening`, `kaaba_rises`, `date_shop`, `noisy_bazaar`, `father_asks`, `apology`, `kaaba_rises_again`, `at_home`.

## The files

| File | What it does |
|---|---|
| `story.py` | The words, voices and timing |
| `drawing.py` | Colors, paper-cut shapes, buildings, stalls, camels, birds, the Kaaba |
| `characters.py` | The people, and the heart inside the boy |
| `world.py` | The whole bazaar, and the date shop |
| `scenes.py` | The eight scenes and the captions |
| `voices.py` | Reads the lines aloud |
| `sound.py` | Wind, birds, footsteps, crowd, chimes, and the final mix |
| `make.py` | Puts everything together |

## Credits

- Story: Protiva Ahammed
- Voices: [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). They are AI voices.
- Font: [Lora](https://github.com/cyrealtype/Lora-Cyrillic)
- The code was written with Claude, an AI assistant by Anthropic.

## License

- **Story, film and pictures:** © 2026 Protiva Ahammed, [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). You may share them with the author's name, but not sell them or share changed versions. See [LICENSE-STORY.md](LICENSE-STORY.md).
- **Code:** MIT. See [LICENSE](LICENSE). This does not include the story or its words.
