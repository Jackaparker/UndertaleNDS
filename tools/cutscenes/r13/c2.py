# A pushed rock reached its switch
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puzzle import *


def cutscene(c: Cutscene):
    check_solved(c)
