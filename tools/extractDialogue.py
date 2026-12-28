"""
Extracts dialogue for rooms added after the original release from a
data.win file and writes it into nitrofs/data/dialogue.

The repository only stores which text keys each dialogue uses (see
DIALOGUE_KEYS); the text itself always comes from your own copy of the game.

Run extractAssets.py, which uses this module.
"""
import os
import re
import struct

# (room, cutscene, dialogue id) -> text keys, in order
DIALOGUE_KEYS = {
    # Toriel, after killing the dummy (missing in the original release)
    (5, 10, 25): ["SCR_TEXT_379", "SCR_TEXT_380"],
    # Room 13 (rock puzzle), talking rock
    (13, 1, 10): ["SCR_TEXT_1562", "SCR_TEXT_1563", "SCR_TEXT_1564"],
    (13, 1, 20): ["SCR_TEXT_1569", "SCR_TEXT_1570"],
    (13, 1, 30): ["SCR_TEXT_1575", "SCR_TEXT_1576"],
    (13, 1, 40): ["SCR_TEXT_1579"],
    (13, 3, 40): ["SCR_TEXT_1579"],
    # Wall signs
    (11, 20, 10): ["obj_readable_room1_68"],
    (12, 1, 10): ["SCR_TEXT_1552"],
    # Room 14 (mouse hole)
    (14, 1, 10): ["obj_cheesetable1_58", "obj_cheesetable1_59"],
    (14, 100, 10): ["SCR_TEXT_131", "SCR_TEXT_132"],
    # Room 16 (spider bake sale)
    (16, 1, 10): ["obj_sign_room_66"],
    (16, 2, 10): ["obj_smallweb_64", "obj_smallweb_65"],
    # Room 17 (frogs)
    (17, 1, 10): ["obj_readable_sign2_55", "obj_readable_sign2_56"],
    (17, 2, 10): [
        "obj_smallfrog_xadvice_59", "obj_smallfrog_xadvice_60", "obj_smallfrog_xadvice_61",
        "obj_smallfrog_xadvice_62", "obj_smallfrog_xadvice_63"],
    (17, 3, 10): [
        "obj_smallfrog_117", "obj_smallfrog_118", "obj_smallfrog_119", "obj_smallfrog_120"],
    (17, 4, 10): ["SCR_TEXT_4477", "SCR_TEXT_4478", "SCR_TEXT_4486",
                  "SCR_TEXT_4487"],
    (17, 5, 10): ["obj_readable_room1_69"],
    # Rooms 18 to 22 (switch puzzles)
    (18, 10, 10): ["SCR_TEXT_1806"],
    (18, 20, 10): ["obj_readable_room1_70"],
    (19, 1, 10): ["SCR_TEXT_492"],
    (19, 20, 10): ["obj_readable_room1_71"],
    (20, 1, 10): ["SCR_TEXT_1806"],
    (20, 2, 10): ["SCR_TEXT_492"],
    (20, 20, 10): ["obj_readable_room1_72"],
    (21, 1, 10): ["SCR_TEXT_1806"],
    (21, 2, 10): ["SCR_TEXT_492"],
    (21, 20, 10): ["obj_readable_room1_73"],
    (22, 1, 10): ["SCR_TEXT_1806"],
    (22, 2, 10): ["SCR_TEXT_492"],
    (22, 20, 10): ["obj_readable_room1_74"],
    # Room 24 (frog) and 26 (Toriel's home)
    (24, 1, 10): [
        "obj_smallfrog_90", "obj_smallfrog_91", "obj_smallfrog_92",
        "obj_smallfrog_93", "obj_smallfrog_94"],
    (26, 100, 10): ["SCR_TEXT_133"],
}

# room -> text key of the name shown in the save menu
ROOM_NAME_KEYS = {
    14: "roomname_ruins12A",
    26: "roomname_ruins19",
}


class DataWin:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.d = f.read()
        if self.d[:4] != b"FORM":
            raise ValueError("Not a GameMaker data.win file")
        self.chunks = {}
        pos = 8
        while pos < len(self.d):
            name = self.d[pos:pos + 4].decode()
            size = self.u32(pos + 4)
            self.chunks[name] = (pos + 8, size)
            pos += 8 + size

    def u32(self, p):
        return struct.unpack_from("<I", self.d, p)[0]

    def i32(self, p):
        return struct.unpack_from("<i", self.d, p)[0]

    def string_at(self, p):
        if p == 0:
            return ""
        return self.d[p:p + self.u32(p - 4)].decode("utf-8", "replace")

    def pointer_list(self, off):
        return [self.u32(off + 4 + 4 * i) for i in range(self.u32(off))]

    def strings(self):
        return [self.string_at(p + 4)
                for p in self.pointer_list(self.chunks["STRG"][0])]

    def code_strings(self, code_name):
        """String constants pushed by a code entry, in order."""
        strg = self.strings()
        bytecode_version = self.d[self.chunks["GEN8"][0] + 1]
        for cp in self.pointer_list(self.chunks["CODE"][0]):
            if self.string_at(self.u32(cp)) != code_name:
                continue
            length = self.u32(cp + 4)
            if bytecode_version >= 15:
                start = cp + 12 + self.i32(cp + 12)
            else:
                start = cp + 8
            out = []
            i = start
            while i < start + length:
                word = self.u32(i)
                op = word >> 24
                data_type = (word >> 16) & 0xf
                size = 4
                if op in (0xC0, 0x84, 0xC1, 0xC2, 0xC3):  # push
                    if data_type == 6:  # string
                        out.append(strg[self.u32(i + 4)])
                    if data_type in (0, 1, 2, 5, 6):
                        size = 8
                    elif data_type == 3:
                        size = 12
                elif op in (0x45, 0x41, 0xD9):
                    size = 8
                i += size
            return out
        raise KeyError(code_name)

    def english_text(self):
        # textdata_en adds every (key, value) pair; value is pushed first
        values = self.code_strings("gml_Script_textdata_en")
        return {k: v for v, k in zip(values[0::2], values[1::2])}


def to_port_format(raw_lines):
    """Converts GameMaker text codes to the port's dialogue format."""
    text = "".join(raw_lines)
    text = re.sub(r"\^\d", "", text)   # typing pauses
    text = text.replace("\\*X", "B")    # button icon: B skips text on DS
    text = re.sub(r"\\[A-Z]\d?", "", text)  # color and face codes
    text = text.replace("%", "")       # end-of-message codes
    text = re.sub(r"&\s*", "\n", text)  # line breaks (drop indent)
    pages = [p for p in text.split("/") if p != ""]
    return "".join(page + "@p\n@c" for page in pages) + "\n"


def write_dialogue(text):
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "nitrofs", "data", "dialogue")
    for (room, cutscene, dialogue), keys in DIALOGUE_KEYS.items():
        out_dir = os.path.join(root, f"r{room}", f"c{cutscene}")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, f"d{dialogue}.txt"), "w",
                  encoding="utf-8") as f:
            f.write(to_port_format([text[k] for k in keys]))
        print(f"Wrote r{room}/c{cutscene}/d{dialogue}.txt")
    names = os.path.join(root, "..", "room_names")
    os.makedirs(names, exist_ok=True)
    for room, key in ROOM_NAME_KEYS.items():
        with open(os.path.join(names, f"{room}.txt"), "w",
                  encoding="utf-8") as f:
            f.write(text[key] + "\n")
        print(f"Wrote room_names/{room}.txt")
