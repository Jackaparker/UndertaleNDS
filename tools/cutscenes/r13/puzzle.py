# Shared helpers for room 13 (rock puzzle)
import typing
if typing.TYPE_CHECKING:
    from tools.CutsceneTypes import *
else:
    from CutsceneTypes import *

ROCK_A_FLAG = FlagOffsets.ROOM_FLAGS + 0    # pushable rock, top row
ROCK_B_FLAG = FlagOffsets.ROOM_FLAGS + 1    # pushable rock, middle row
TALK_ROCK_FLAG = FlagOffsets.ROOM_FLAGS + 2  # the rock that talks, bottom row
TALK_ROCK_STATE = FlagOffsets.ROOM_FLAGS + 3
SOLVED_FLAG = 242  # persistent: room 13 puzzle solved

TALK_ROCK = Target(TargetType.SPRITE, 2)
SPIKE_SPRITES = range(3, 9)
SPIKE_COLLIDER = 0


def rock_text(c: Cutscene, text_id: int):
    c.dialogue_centered(text_id, "", 0, 0, "", "",
                        Target(TargetType.NULL), "", "",
                        type_sound="SND_TXT1.wav")
    c.wait(WaitTypes.DIALOGUE)


def check_solved(c: Cutscene):
    """Lowers the spikes once all three rocks sit on their switches."""
    c.cmp_flag(ROCK_A_FLAG, "==", 1)
    not_a = c.jump_if_not()
    c.cmp_flag(ROCK_B_FLAG, "==", 1)
    not_b = c.jump_if_not()
    c.cmp_flag(TALK_ROCK_FLAG, "==", 1)
    not_c = c.jump_if_not()

    for sprite_id in SPIKE_SPRITES:
        c.set_animation(Target(TargetType.SPRITE, sprite_id), "down")
    c.set_collider_enabled(SPIKE_COLLIDER, False)
    c.set_flag(SOLVED_FLAG, 1)

    c.bind(not_a)
    c.bind(not_b)
    c.bind(not_c)
