"""Unit-cost Levenshtein distance with a shared full-matrix recurrence."""

from typing import NamedTuple


class Detection(NamedTuple):
    prefix: int
    suffix: int
    category: str


def _dp(a: str, b: str) -> int:
    m, n = len(a), len(b)
    matrix = [[0] * (n + 1) for _ in range(m + 1)]
    matrix[0] = list(range(n + 1))
    for i in range(1, m + 1):
        matrix[i][0] = i
    for i, char_a in enumerate(a, 1):
        row, previous = matrix[i], matrix[i - 1]
        for j, char_b in enumerate(b, 1):
            row[j] = min(previous[j] + 1, row[j - 1] + 1,
                         previous[j - 1] + (char_a != char_b))
    return matrix[m][n]


def common_prefix(a: str, b: str) -> int:
    limit = min(len(a), len(b))
    p = 0
    while p < limit and a[p] == b[p]:
        p += 1
    return p


def common_suffix(a: str, b: str, prefix: int = 0) -> int:
    limit = min(len(a), len(b)) - prefix
    s = 0
    while s < limit and a[-s - 1] == b[-s - 1]:
        s += 1
    return s


def detect(a: str, b: str) -> Detection:
    p = common_prefix(a, b)
    s = common_suffix(a, b, p)
    if p and s:
        category = "Combined"
    elif p:
        category = "Prefix"
    elif s:
        category = "Suffix"
    else:
        category = "None"
    return Detection(p, s, category)


def _residual_distance(a: str, b: str) -> int:
    if not a or not b:
        return len(a) + len(b)
    return _dp(a, b)


def v1(a: str, b: str) -> int:
    return _dp(a, b)


def v2(a: str, b: str) -> int:
    p = common_prefix(a, b)
    return _residual_distance(a[p:], b[p:])


def v3(a: str, b: str) -> int:
    s = common_suffix(a, b)
    return _residual_distance(a[:len(a) - s], b[:len(b) - s])


def v4(a: str, b: str) -> int:
    p = common_prefix(a, b)
    s = common_suffix(a, b, p)
    return _residual_distance(a[p:len(a) - s], b[p:len(b) - s])


def v5(a: str, b: str) -> int:
    p, s, _ = detect(a, b)
    return _residual_distance(a[p:len(a) - s], b[p:len(b) - s])


VERSIONS = {"V1": v1, "V2": v2, "V3": v3, "V4": v4, "V5": v5}
