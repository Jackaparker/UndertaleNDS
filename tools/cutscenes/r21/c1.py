# The right switch
import typing
if typing.TYPE_CHECKING:
    from tools.CutsceneTypes import *
else:
    from CutsceneTypes import *


def cutscene(c: Cutscene):
    c.player_control(False)
    c.play_sfx("snd_noise.wav")
    c.play_sfx("snd_screenshake.wav")
    for sprite_id in range(3, 5):
        c.set_animation(Target(TargetType.SPRITE, sprite_id), "down")
    c.set_collider_enabled(0, False)
    c.set_flag(FlagOffsets.ROOM21_SOLVED, 1)
    c.dialogue_centered(10, "", 0, 0, "", "",
                        Target(TargetType.NULL), "", "",
                        type_sound="SND_TXT1.wav")
    c.wait(WaitTypes.DIALOGUE)
