# ============================================================
# mini_numpy.py
# جایگزین سبک numpy برای استفاده در اندروید
# ============================================================

import random as _random
import math as _math


def mean(data):
    if not data:
        return 0.0
    return sum(data) / len(data)


def maximum(a, b):
    return a if a > b else b


def minimum(a, b):
    return a if a < b else b


def abs(x):
    return x if x >= 0 else -x


def cumsum(data):
    result = []
    total = 0
    for x in data:
        total += x
        result.append(total)
    return result


def randint(low, high, size=None):
    if size is None:
        return _random.randint(low, high)
    return [_random.randint(low, high) for _ in range(size)]


def randn(size=None):
    if size is None:
        return _random.gauss(0, 1)
    return [_random.gauss(0, 1) for _ in range(size)]


class random:
    @staticmethod
    def seed(s):
        _random.seed(s)

    @staticmethod
    def randn(size=None):
        return randn(size)

    @staticmethod
    def randint(low, high, size=None):
        return randint(low, high, size)
