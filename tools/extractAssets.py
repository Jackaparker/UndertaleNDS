"""
Extracts everything that rooms and battles added after the original release
need from a data.win file: dialogue, battle texts, sprites and sounds.

None of it is stored in the repository, it always comes from your own copy of
the game.

Usage: python extractAssets.py path/to/data.win
"""
import io
import os
import re
import struct
import sys

from PIL import Image

from extractDialogue import DataWin, write_dialogue

TOOLS = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(TOOLS, "..", "nitrofs", "data")
AUDIO = os.path.join(TOOLS, "..", "nitrofs", "z_audio")

# output image in tools/spr -> [(sprite, frame), ...], stacked vertically
SPRITES = {
    "battle/flybullet": [("spr_flybullet", 0), ("spr_flybullet", 1)],
    "battle/frogbullet": [("spr_frogbullet_stop", 0), ("spr_frogbullet_go", 0)],
    "battle/heartbreak": [("spr_heartbreak", 0)],
    "battle/heartshards": [("spr_heartshards", i) for i in range(4)],
}

SOUNDS = ["snd_hurt1", "snd_damage", "snd_break1", "snd_break2",
          "snd_levelup", "snd_noise", "snd_escaped", "snd_vaporized"]

# Text printed over the battle menu
FLAVOR_TEXTS = {
    10: "SCR_TEXT_7089",      # Froggit encounter
    11: "obj_froggit_184",
    12: "obj_froggit_185",
    13: "obj_froggit_186",
    14: "obj_froggit_187",
    15: "obj_froggit_188",    # can be spared
    16: "obj_froggit_189",    # low HP
}

# (cutscene, dialogue id) -> key, for the encounters in cutscenes/r2000
BATTLE_DIALOGUE = {
    (1, 10): "obj_froggit_30",
    (1, 11): "obj_froggit_31",
    (1, 12): "obj_froggit_32",
    (1, 13): "obj_froggit_33",
    (1, 14): "obj_froggit_36",
    (1, 15): "obj_froggit_39",
    (1, 20): "obj_froggit_205",
    (1, 21): "obj_froggit_225",
    (1, 22): "obj_froggit_214",
}


def clean(text):
    text = re.sub(r"\^\d", "", text)
    text = re.sub(r"\\[A-Z]\d?", "", text)
    for code in "%/^":
        text = text.replace(code, "")
    return re.sub(r"&\s*", "\n", text).strip()


def left_aligned(text):
    """@| indents the lines after a '* ', @< goes back to the margin"""
    text = clean(text)
    if not text.startswith("* "):
        return text
    paragraphs = text[2:].split("\n* ")
    return "@<\n".join("* @|" + p for p in paragraphs)


def write_text(path, text):
    path = os.path.join(DATA, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def write_battle_texts(text):
    for text_id, key in FLAVOR_TEXTS.items():
        write_text(f"flavorTexts/{text_id}.txt", left_aligned(text[key]) + "\n")
    for (cutscene, dialogue), key in BATTLE_DIALOGUE.items():
        write_text(f"dialogue/r2000/c{cutscene}/d{dialogue}.txt",
                   left_aligned(text[key]) + "@p\n@c\n")
    # Missing in the original release: the dummy has nothing to say
    write_text("dialogue/r5/c10/d20.txt", "@c...@p\n")
    write_text("battle_love.txt", clean(text["obj_battlecontroller_287"]))
    first = clean(text["obj_heartdefeated_0_0"])
    second = clean(text["obj_heartdefeated_0_1"].replace("\\[C]", "@NAME"))
    write_text("game_over.txt",
               first + "@p\n@c" + second.replace("@NAME", "%s") + "@p\n@c\n")


def write_sprites(data):
    sprites = {data.string_at(data.u32(p)): p
               for p in data.pointer_list(data.chunks["SPRT"][0])}
    pages = {}

    def frame_image(name, frame):
        sprite = sprites[name]
        size = data.u32(sprite + 4), data.u32(sprite + 8)
        item = data.u32(sprite + 0x3c + 4 * frame)
        sx, sy, sw, sh, tx, ty, _, _, _, _, page = \
            struct.unpack_from("<11H", data.d, item)
        if page not in pages:
            entry = data.pointer_list(data.chunks["TXTR"][0])[page]
            start = data.u32(entry + 4)
            pages[page] = Image.open(io.BytesIO(data.d[start:])).convert("RGBA")
        image = Image.new("RGBA", size)
        image.paste(pages[page].crop((sx, sy, sx + sw, sy + sh)), (tx, ty))
        return image

    for out, frames in SPRITES.items():
        images = [frame_image(*frame) for frame in frames]
        width, height = images[0].size
        strip = Image.new("RGBA", (width, height * len(images)))
        for i, image in enumerate(images):
            strip.paste(image, (0, height * i))
        strip.save(os.path.join(TOOLS, "spr", out + ".png"))


def write_sounds(data):
    audio = data.pointer_list(data.chunks["AUDO"][0])
    for sound in data.pointer_list(data.chunks["SOND"][0]):
        name = data.string_at(data.u32(sound))
        if name not in SOUNDS:
            continue
        start = audio[data.u32(sound + 32)]
        wav = data.d[start + 4:start + 4 + data.u32(start)]
        with open(os.path.join(AUDIO, name + ".wav"), "wb") as f:
            f.write(wav)


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    data = DataWin(sys.argv[1])
    text = data.english_text()
    write_dialogue(text)
    write_battle_texts(text)
    write_sprites(data)
    write_sounds(data)
    print("Done, now run all.py")


if __name__ == "__main__":
    main()
