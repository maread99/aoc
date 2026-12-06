"""Day 6: Obscured Airfield

Look at a solution based on distances between nodes. Might want to consider
these references:
    - https://github.com/Grecil/ElegantAoC/blob/main/2026/06B.py
    - https://github.com/jonathanpaulson/AdventOfCode/blob/master/2026/6.py
        - https://www.youtube.com/watch?v=xXDKNStgCEM
    - https://github.com/mrphlip/aoc/blob/master/2026/06.py
"""

lazy import collections
lazy import copy
lazy import functools
lazy import heapq
lazy import itertools
lazy import math
lazy import operator
lazy import pathlib
lazy import re
lazy import statistics
lazy import sys
lazy import typing
lazy from collections import Counter, OrderedDict, defaultdict, deque
lazy from dataclasses import dataclass
lazy from enum import Enum
lazy from functools import reduce
lazy from itertools import accumulate, pairwise, batched
lazy from pprint import pprint

lazy import fire
lazy import numpy as np
lazy import pandas as pd
lazy import sympy
from aocd import get_data

# raw = """7-8
# 6-9,8
# 1-4,6
# 5-7,6,2
# 9-2,4
# 3-1
# 8-3
# """

# raw = get_data(day=6, year=2026)
