# Perception of a Pure Heart

**A story by Protiva Ahammed**

A short animated story (2 min 12 s) about a our heart. It sees according to its light. If the heart is pure the world is clear and we can see it as it is. If it is rusted by sin, wrong-doings it darken pur perception and makes everything dark. As almighty say It is not they are blind ; it is the heart which is blind.   
A little boys pure heart sees the Kaba as megestic as it touches the heaven, he is amazed by the megestic of Kaba. But with a simple wrong-doing of eating a date collecting from a shop-floor with out telling the owner made it unlawful.It deemed the light of the heart. The Kaba is always magestic as it is touching the heavens. With the rusted heart the boy could not see it anymore; the bazar, the srroundings, matters of the word become so loud in darken heart that the boy can not see it anymore.  

Therefore, gurd your heart for Allah because he gave it as a responsibilities. An simple things or ignorance rust it and it gradually corrupts us. It ends up limiting out vision. So return to your creator the most merciful in heaste when you have time.

Every picture and sound in the film is made by Python code. There are no drawings, photos or recordings.

| | |
|---|---|
| ![The bazaar at sunrise](preview/opening.jpg) | ![The Kaaba reaches the sky](preview/kaaba_rises.jpg) |
| ![The noisy bazaar](preview/noisy_bazaar.jpg) | ![At home](preview/at_home.jpg) |

**[Watch the film (720p)](preview/film-720p.mp4)**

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
