# Falling through the weak floor
import typing
if typing.TYPE_CHECKING:
    from tools.CutsceneTypes import *
else:
    from CutsceneTypes import *


def cutscene(c: Cutscene):
    c.player_control(False)
    c.load_sprite_relative(0, 29-(10//2), 0, Target(TargetType.PLAYER))
    c.wait(WaitTypes.FRAMES, 50)
    c.set_animation(Target(TargetType.PLAYER), "spin")
    c.move_in_frames(Target(TargetType.PLAYER), -20, 335, 150)
    c.wait(WaitTypes.FRAMES, 150)
    c.set_animation(Target(TargetType.PLAYER), "rightIdle")
