# The rock reached its switch: lower the spikes
import typing
if typing.TYPE_CHECKING:
    from tools.CutsceneTypes import *
else:
    from CutsceneTypes import *

SPIKE_COLLIDER = 0
SPIKE_SPRITES = range(2, 8)


def cutscene(c: Cutscene):
    for sprite_id in SPIKE_SPRITES:
        c.set_animation(Target(TargetType.SPRITE, sprite_id), "down")
    c.set_collider_enabled(SPIKE_COLLIDER, False)
    c.set_flag(FlagOffsets.ROOM11_SOLVED, 1)
