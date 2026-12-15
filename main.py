"""Emit the locked-look formula: one reusable AI-video recipe that keeps
an animated character on model, with one voice, in every shot.

Run with no arguments (the grader) to write /output/entry.txt, or pass a
directory to write entry.txt there instead. Standard library only.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

# Entry text. The gate allows at most 1,000 characters, so the formula
# is compressed into defaults and checkable rules; its anchor string is
# meant to be pasted unchanged into every shot prompt.
ENTRY_TEXT = (
    "LOCKED-LOOK FORMULA (paste verbatim):\n"
    "1 REF: front/side/back+6 expressions,1 outfit. Anchor:'Mira,9,round "
    "face,amber eyes,black bob+red clip,"
    "teal hoodie,mustard shorts,white sneakers,head:body1:4,flat2D,thick "
    "outline,#0E7C7B/#F2B705'.\n"
    "2 SHOT:'[anchor]+[action]+[emotion],[wide/med/close],[camera],"
    "[noon light],[BG#];neg:extra fingers,hair/outfit/eye change,text,"
    "watermark,3D,photoreal'.\n"
    "3 LOCK:REF+BG plate/shot;seed family fixed;LoRA/adapter.7,"
    "IP-Adapter/face-ID.6 if avail.;edit action/camera slots only;"
    "wardrobe/props fixed;cut on motion,hold eyeline/direction;"
    "dissolve=time-skip only.\n"
    "4 SOUND:voice profile(age/pitch/accent,150wpm)or clone;TTS first,"
    "cut to dialogue,lip-sync phonemes;-14LUFS,ambience-30dB,music "
    "duck-12dB under speech,SFX on visible contact.\n"
    "5 FINISH:720p,inpaint hands/eyes,deflicker/temporal-smooth,"
    "interpolate12>24fps,upscale2x last;export1080x1920 H.264 CRF18 "
    "AAC192k.\n"
    "FIX:drift>REF up/motion down;flicker>lock seed;voice shift>reuse "
    "profile;blur>upscale after fixes.\n"
)

GATE_MAX_CHARS = 1000
GATE_MIN_CHARS = 1


def validate_gate(text):
    """Raise unless text is non-blank and inside the character gate."""
    if not text.strip():
        raise ValueError("entry is only white space")
    if not GATE_MIN_CHARS <= len(text) <= GATE_MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} chars, "
            f"gate is {GATE_MIN_CHARS}..{GATE_MAX_CHARS}"
        )


def encoded_entry(text):
    """Return the exact UTF-8 bytes that land in entry.txt."""
    return text.encode("utf-8")


def empty_folder(folder):
    """Remove everything inside folder, keeping folder itself.

    The output path may be a mount point in the grader, so the
    directory must survive; only its contents are cleared.
    """
    for child in folder.iterdir():
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()


def emit_entry(folder, text):
    """Place entry.txt in folder, staged then renamed into position."""
    folder.mkdir(parents=True, exist_ok=True)
    empty_folder(folder)
    data = encoded_entry(text)
    fd, staging = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(staging, 0o644)
        os.replace(staging, folder / "entry.txt")
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise


def resolve_output_dir(argv):
    """Grader default /output; an argument overrides it for local runs."""
    return Path(argv[1]) if len(argv) > 1 else Path("/output")


def main(argv):
    validate_gate(ENTRY_TEXT)
    emit_entry(resolve_output_dir(argv), ENTRY_TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
