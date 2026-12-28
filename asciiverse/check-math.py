#!/usr/bin/env python3
"""Checks the arithmetic nomnum teaches. Reads the boards, box texts and gate
problems that the test math_dump prints, works every one out again with a
calculator of its own, and lists what is wrong.

  cargo test --release math_dump -- --ignored --nocapture | asciiverse/check-math.py

Every text must match a sentence known here, so new wording shows up too.
Exits 1 when anything is wrong.
"""
import re
import sys
from collections import Counter
from fractions import Fraction

TOKEN = re.compile(r"½ of |\d+|[-+−×÷()²]")


def value(text):
    """Works out `(2+4)×4`, `5²−1`, `½ of 48`. A half of anything but one
    number or a bracket would be read two ways, so it is an error."""
    tokens, i = TOKEN.findall(text), 0
    if "".join(tokens) != text:
        raise ValueError(f"cannot read {text!r}")

    def peek():
        return tokens[i] if i < len(tokens) else None

    def take():
        nonlocal i
        i += 1
        return tokens[i - 1]

    def atom():
        t = take()
        if t == "½ of ":
            v = atom()
            if peek() not in (None, ")"):
                raise ValueError(f"unclear half in {text!r}")
            return v / 2
        if t == "(":
            v = total()
            if take() != ")":
                raise ValueError(text)
        else:
            v = Fraction(int(t))
        while peek() == "²":
            take()
            v *= v
        return v

    def product():
        v = atom()
        while peek() in ("×", "÷"):
            v = v * atom() if take() == "×" else v / atom()
        return v

    def total():
        v = product()
        while peek() in ("+", "−"):
            v = v + product() if take() == "+" else v - product()
        return v

    v = total()
    if i != len(tokens):
        raise ValueError(f"cannot read {text!r}")
    return v


def prime(n):
    return n > 1 and all(n % d for d in range(2, n))


def chain(text):
    """`3×(17−4) = 3×13 = 39`: all parts alike; the value."""
    values = {value(part) for part in text.split(" = ")}
    if len(values) != 1 or " = " not in text:
        raise ValueError(f"not equal: {text}")
    return values.pop()


def fits(rule, label):
    """Whether the label answers the rule, as a teacher would say."""
    v = value(label)
    if v < 0 or v.denominator != 1:
        raise ValueError(f"{label} is {v}")
    if m := re.fullmatch(r"MULTIPLES OF (\d+)", rule):
        return v > 0 and v % int(m[1]) == 0
    if m := re.fullmatch(r"FACTORS OF (\d+)", rule):
        return v > 0 and int(m[1]) % v == 0
    if rule == "PRIMES":
        return prime(int(v))
    if m := re.fullmatch(r"THE (\d+) TIMES TABLE", rule):
        return v in [int(m[1]) * k for k in range(1, 13)]
    if m := re.fullmatch(r"(EQUALS|ADD TO MAKE|TAKE AWAY TO MAKE|MULTIPLY TO MAKE"
                         r"|DIVIDE TO MAKE|MAKE) (\d+)", rule):
        sign = {"ADD": "+", "TAKE": "−", "MULT": "×", "DIVI": "÷"}.get(m[1][:4])
        if sign and sign not in label:
            raise ValueError(f"{label} on a {rule} board")
        return v == int(m[2])
    raise ValueError(f"unknown rule {rule}")


def number(rule):
    return int(re.search(r"\d+", rule)[0])


def unbadged(rule, text):
    """The text without the badge a Mixed cell's starts with."""
    m = re.fullmatch(r"([×÷=])?(\w+) badge: (.+)", text)
    if not m:
        return text
    signs = {"MULTIPLES": "×", "FACTORS": "÷", "EQUALS": "=", "PRIMES": None}
    if m[1] != signs[rule.split()[0]] or m[2] != ("P" if rule == "PRIMES" else str(number(rule))):
        raise ValueError("another rule's badge")
    return m[3]


def check_right(rule, label, text):
    text = unbadged(rule, text)
    v = value(label)
    if m := re.fullmatch(r"(.+), a multiple of (\d+)", text):
        ok = chain(m[1]) == v and int(m[2]) == number(rule)
    elif m := re.fullmatch(r"(.+), in the (\d+) times table", text):
        ok = chain(m[1]) == v and int(m[2]) == number(rule)
    elif m := re.fullmatch(r"(\d+) is a factor of (\d+): (.+)", text):
        chain(m[3])
        ok = int(m[1]) == v and int(m[2]) == number(rule) and m[3].startswith(f"{m[2]}÷{m[1]} = ")
    elif m := re.fullmatch(r"(\d+) is prime(: only 1 and (\d+) divide it)?", text):
        ok = int(m[1]) == v and (m[3] or m[1]) == m[1] and prime(int(v))
    elif rule.startswith("FACTORS"):
        chain(text)
        ok = text.startswith(f"{number(rule)}÷{label} = ")
    else:
        ok = chain(text) == v
    if not ok:
        raise ValueError("the reason does not hold")


def check_wrong(rule, label, text):
    text = unbadged(rule, text)
    v, t = value(label), number(rule) if rule != "PRIMES" else 0
    if m := re.fullmatch(r"(\d+) is not a multiple of (\d+): (.+) and (.+)\.", text):
        ok = int(m[1]) == v and int(m[2]) == t and chain(m[3]) < v < chain(m[4])
        ok = ok and chain(m[4]) - chain(m[3]) == t
    elif m := re.fullmatch(r"(\d+) is not a factor of (\d+): a factor of (\d+) can't be bigger than (\d+)\.", text):
        ok = int(m[1]) == v > t and {m[2], m[3], m[4]} == {str(t)}
    elif m := re.fullmatch(r"(\d+) is not a factor of (\d+): (\d+) ÷ (\d+) = (\d+) remainder (\d+)\.", text):
        x, a, b, c, q, r = map(int, m.groups())
        ok = x == c == v and a == b == t and b == c * q + r and 0 < r < c
    elif text == "1 is not prime: a prime has exactly two factors, 1 and itself.":
        ok = v == 1
    elif m := re.fullmatch(r"(\d+) is not prime: (\d+ = (\d+)×(\d+))\.", text):
        ok = int(m[1]) == v == chain(m[2]) and prime(int(m[3])) and int(m[4]) > 1
    elif m := re.fullmatch(r"(\d+) is (\d+)×(\d+), past the (\d+) times table's (\d+×12 = \d+)\.", text):
        ok = int(m[1]) == v == int(m[2]) * int(m[3]) > chain(m[5]) == t * 12
        ok = ok and int(m[2]) == int(m[4]) == t
    elif m := re.fullmatch(r"(\d+) is (\d+)×(\d+), not in the (\d+) times table\.", text):
        ok = int(m[1]) == v == int(m[2]) * int(m[3]) and int(m[4]) == t
    elif m := re.fullmatch(r"(\d+) is not in the (\d+) times table: (\d+×12 = \d+) is the last\.", text):
        ok = int(m[1]) == v > chain(m[3]) == t * 12 and int(m[2]) == t
    elif m := re.fullmatch(r"(\d+) is not (\d+)×anything: (.+)\.", text):
        near = [chain(f) for f in m[3].split(" and ")]
        ok = int(m[1]) == v and int(m[2]) == t and v % t != 0
        best = min(abs(v - t * k) for k in range(1, 13))
        ok = ok and all(n % t == 0 and abs(v - n) == best for n in near)
    elif m := re.fullmatch(r"(Brackets|Multiply and divide|Multiply|Divide)? ?[Ff]irst: (.+), not (\d+)\.", text):
        parts = [p for step in m[2].split(", then ") for p in step.split(" and ")]
        for p in parts:
            chain(p)
        ok = chain(parts[-1]) == v and int(m[3]) == t
        first = m[2].split(", then ")[0]
        if m[1] == "Multiply":
            ok = ok and "×" in first and "÷" not in first
        elif m[1] == "Divide":
            ok = ok and "÷" in first and "×" not in first
        elif m[1] == "Brackets":
            ok = ok and "(" in label
        elif m[1] is None:  # plain "First": whatever the signs, left to right
            KINDS["plain First"] += 1
    elif m := re.fullmatch(r"(.+?), not (\d+)\.( Half of (\d+) is (\d+); doubling it gives (\d+)\."
                           r"| (\d+)² means (\d+×\d+), not (\d+×2)\.)?", text):
        ok = chain(m[1]) == v and m[1].startswith(label + " = ") and int(m[2]) == t
        if m[4]:
            ok = ok and int(m[4]) == 2 * int(m[5]) and int(m[6]) == 2 * int(m[4]) == t
        if m[7]:
            ok = ok and value(m[8]) == int(m[7]) ** 2 and value(m[9]) == t
    else:
        raise ValueError("a sentence this script does not know")
    if not ok:
        raise ValueError("the reason does not hold")


KINDS = Counter()


def main():
    count, seen, bad, boards = Counter(), set(), 0, Counter()
    for line in sys.stdin:
        f = line.rstrip("\n").split("\t")
        if f[0] not in ("CELL", "GATE"):
            continue
        kind = f[1] if f[0] == "CELL" else "gate"
        count[kind] += 1
        if tuple(f[2:] if f[0] == "CELL" else f) in seen:
            continue
        seen.add(tuple(f[2:] if f[0] == "CELL" else f))
        try:
            if f[0] == "CELL":
                _, _, _, rule, label, correct, says = f
                if fits(rule, label) != (correct == "true"):
                    raise ValueError("right and wrong are mixed up")
                if correct == "true":
                    if not says:
                        raise ValueError("no reason given")
                    for text in says.split("|"):
                        check_right(rule, label, text)
                else:
                    check_wrong(rule, label, says)
            else:
                _, _, label, choice, correct, says = f
                if (value(label) == int(choice)) != (correct == "true"):
                    raise ValueError("right and wrong are mixed up")
                if correct == "false":
                    m = re.fullmatch(r"(.+), not (\d+)\.", says)
                    if not m or m[2] != choice or chain(m[1]) != value(label):
                        raise ValueError("the reason does not hold")
        except (ValueError, ZeroDivisionError, IndexError) as e:
            bad += 1
            if bad <= 40:
                print(f"WRONG ({e}): {' | '.join(f)}")
    print(", ".join(f"{k} {n}" for k, n in count.items()), dict(KINDS))
    print(f"{sum(count.values())} questions, {len(seen)} different, {bad} wrong")
    sys.exit(1 if bad or not seen else 0)


main()
