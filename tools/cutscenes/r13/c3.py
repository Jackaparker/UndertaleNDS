# Talking to the rock after the puzzle is solved
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puzzle import *


def cutscene(c: Cutscene):
    c.player_control(False)
    rock_text(c, 40)
