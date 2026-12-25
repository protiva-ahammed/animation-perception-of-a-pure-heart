"""The words and the timing of the film. Start here if you want to change the story.

After changing the words of a line, run:  python make.py --new-voices
"""

import json
from pathlib import Path

TITLE = "Perception of a Pure Heart"
BUILD = Path(__file__).parent / "build"

# Kokoro voice, speed, and pitch change in semitones (higher sounds younger).
VOICES = {
    "narrator": ("bf_emma", 0.90, 0.0),
    "father": ("bm_george", 0.92, 0.0),
    "boy": ("af_bella", 0.95, 3.2),
    "shopkeeper": ("am_michael", 0.95, -0.8),
}

# "say" is what the voice reads, "caption" is what is written on the screen.
# "voice_over": the father narrates, so his name is not shown.
LINES = {
    "long_ago": {
        "speaker": "narrator",
        "say": "Long ago, a boy walked with his father through the old bazaar, beside the Kaaba.",
        "caption": "Long ago, a boy walked with his father\nthrough the old bazaar beside the Kaaba.",
    },
    "majestic": {
        "speaker": "boy",
        "say": "Father, look! The Kaaba is so majestic, it reaches the sky!",
        "caption": "Father, look! The Kaaba is so majestic,\nit reaches the sky!",
    },
    "beautiful": {
        "speaker": "father",
        "say": "What a beautiful thing to see, my son.",
        "caption": "What a beautiful thing to see, my son.",
    },
    "shop_of_dates": {
        "speaker": "narrator",
        "say": "On the way, they passed a shop full of dates.",
        "caption": "On the way, they passed a shop full of dates.",
    },
    "fallen_date": {
        "speaker": "narrator",
        "say": "One date had fallen on the floor.",
        "caption": "One date had fallen on the floor.",
    },
    "why": {
        "speaker": "boy",
        "say": "Father, why doesn't the Kaaba touch the sky anymore?",
        "caption": "Father, why doesn't the Kaaba\ntouch the sky anymore?",
    },
    "something_wrong": {
        "speaker": "father",
        "say": "Son, did you do something wrong?",
        "caption": "Son, did you do something wrong?",
    },
    "only_a_date": {
        "speaker": "boy",
        "say": "Nothing... I only ate a date, from the floor of a shop.",
        "caption": "Nothing... I only ate a date\nfrom the floor of a shop.",
    },
    "belonged": {
        "speaker": "father",
        "say": "That date belonged to someone, my son. Come, let us tell him.",
        "caption": "That date belonged to someone, my son.\nCome, let us tell him.",
    },
    "sorry": {
        "speaker": "father",
        "say": "My son ate one of your dates without asking. We are sorry.",
        "caption": "My son ate one of your dates\nwithout asking. We are sorry.",
    },
    "no_worries": {
        "speaker": "shopkeeper",
        "say": "It's okay, no worries! I give it to you, little boy.",
        "caption": "It's okay, no worries!\nI give it to you, little boy.",
    },
    "again": {
        "speaker": "boy",
        "say": "Look, Father! The Kaaba touches the sky again!",
        "caption": "Look, Father!\nThe Kaaba touches the sky again!",
    },
    "stealing": {
        "speaker": "father",
        "voice_over": True,
        "say": "Taking something without telling its owner is stealing, and stealing is a sin.",
        "caption": "Taking something without telling its owner\nis stealing, and stealing is a sin.",
    },
    "rust": {
        "speaker": "father",
        "voice_over": True,
        "say": "Sin rusts the heart, takes away its light, and limits our perception.",
        "caption": "Sin rusts the heart, takes away its light,\nand limits our perception.",
    },
    "correcting": {
        "speaker": "father",
        "voice_over": True,
        "say": "Correcting ourselves makes the rust go away, and clears our perception.",
        "caption": "Correcting ourselves makes the rust go away,\nand clears our perception.",
    },
}

# The eight scenes in order. "lines" says when each line starts, in seconds from the start of the scene.
SCENES = [
    {"name": "opening", "seconds": 8, "lines": {"long_ago": 1.0}, "caption_x": {"long_ago": 1400}},
    {
        "name": "kaaba_rises",
        "seconds": 14,
        "lines": {"majestic": 2.9, "beautiful": 9.4},
        "caption_x": {"majestic": 1400},
    },
    {"name": "date_shop", "seconds": 25, "lines": {"shop_of_dates": 1.0, "fallen_date": 5.7}},
    {"name": "noisy_bazaar", "seconds": 14, "lines": {"why": 8.4}, "caption_top": True},
    {"name": "father_asks", "seconds": 20, "lines": {"something_wrong": 2.7, "only_a_date": 6.4, "belonged": 12.6}},
    {"name": "apology", "seconds": 16, "lines": {"sorry": 4.2, "no_worries": 9.4}},
    {"name": "kaaba_rises_again", "seconds": 11, "lines": {"again": 0.9}, "caption_x": {"again": 1400}},
    {"name": "at_home", "seconds": 24, "lines": {"stealing": 1.8, "rust": 8.0, "correcting": 14.6}},
]

_seconds = {}


def voice_seconds(key):
    """How long the recorded voice of a line is."""
    if not _seconds:
        _seconds.update(json.loads((BUILD / "voices" / "seconds.json").read_text()))
    return _seconds[key]
