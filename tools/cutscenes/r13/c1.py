# Talking to the rock that won't be pushed
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puzzle import *


def cutscene(c: Cutscene):
    c.player_control(False)

    c.cmp_flag(TALK_ROCK_STATE, "==", 0)
    first = c.jump_if()
    c.cmp_flag(TALK_ROCK_STATE, "==", 1)
    second = c.jump_if()
    c.cmp_flag(TALK_ROCK_STATE, "==", 2)
    third = c.jump_if()

    # Already on the switch
    rock_text(c, 40)
    end = c.jump()

    # 1st talk: moves over a bit
    c.bind(first)
    rock_text(c, 10)
    c.move_in_frames(TALK_ROCK, 20, 0, 20)
    c.wait(WaitTypes.FRAMES, 20)
    c.set_flag(TALK_ROCK_STATE, 1)
    end1 = c.jump()

    # 2nd talk: goes the wrong way
    c.bind(second)
    rock_text(c, 20)
    c.move_in_frames(TALK_ROCK, -20, 0, 20)
    c.wait(WaitTypes.FRAMES, 20)
    c.set_flag(TALK_ROCK_STATE, 2)
    end2 = c.jump()

    # 3rd talk: onto the switch
    c.bind(third)
    rock_text(c, 30)
    c.move_in_frames(TALK_ROCK, 279 - 219, 0, 40)
    c.wait(WaitTypes.FRAMES, 40)
    c.set_flag(TALK_ROCK_STATE, 3)
    c.set_flag(TALK_ROCK_FLAG, 1)
    check_solved(c)

    c.bind(end)
    c.bind(end1)
    c.bind(end2)
