from collections import defaultdict, deque


# 第一题 NFA
states = set(range(6))
alphabet = {"a", "b"}
eps = {
    0: {2, 3},
    4: {1, 2, 3, 5},
    5: {2},
}
trans = {
    (0, "a"): {1},
    (0, "b"): {0},
    (1, "b"): {4},
    (2, "a"): {1},
    (3, "a"): {1},
}


def eclose(seed):
    result = set(seed)
    stack = list(seed)
    while stack:
        state = stack.pop()
        for nxt in eps.get(state, set()):
            if nxt not in result:
                result.add(nxt)
                stack.append(nxt)
    return frozenset(result)


def dtrans(group, symbol):
    move = set()
    for state in group:
        move |= trans.get((state, symbol), set())
    return eclose(move) if move else frozenset()


A = eclose({0})
B = dtrans(A, "a")
C = dtrans(B, "b")
assert A == frozenset({0, 2, 3})
assert B == frozenset({1})
assert C == frozenset({1, 2, 3, 4, 5})
assert dtrans(A, "b") == A
assert dtrans(C, "a") == B
assert dtrans(C, "b") == C
assert not dtrans(B, "a")

current = A
trace = [current]
for char in "babbab":
    current = dtrans(current, char)
    trace.append(current)
assert current & {3, 4}


# 第三题消除左递归后的文法
grammar = {
    "I": [("{", "L", "}"), ("n",)],
    "L": [("I", "Q")],
    "Q": [(",", "L", "Q"), tuple()],
}
nonterminals = set(grammar)
terminals = {"{", "}", ",", "n"}
EPS = "ε"


def first_of_sequence(seq, first):
    if not seq:
        return {EPS}
    result = set()
    nullable = True
    for symbol in seq:
        if symbol in terminals:
            result.add(symbol)
            nullable = False
            break
        result |= first[symbol] - {EPS}
        if EPS not in first[symbol]:
            nullable = False
            break
    if nullable:
        result.add(EPS)
    return result


first = {nt: set() for nt in nonterminals}
changed = True
while changed:
    changed = False
    for left, alternatives in grammar.items():
        for right in alternatives:
            before = len(first[left])
            first[left] |= first_of_sequence(right, first)
            changed |= len(first[left]) != before

follow = {nt: set() for nt in nonterminals}
follow["I"].add("$")
changed = True
while changed:
    changed = False
    for left, alternatives in grammar.items():
        for right in alternatives:
            for index, symbol in enumerate(right):
                if symbol not in nonterminals:
                    continue
                suffix_first = first_of_sequence(right[index + 1 :], first)
                before = len(follow[symbol])
                follow[symbol] |= suffix_first - {EPS}
                if EPS in suffix_first:
                    follow[symbol] |= follow[left]
                changed |= len(follow[symbol]) != before

assert first == {
    "I": {"{", "n"},
    "L": {"{", "n"},
    "Q": {",", EPS},
}
assert follow == {
    "I": {"$", ",", "}"},
    "L": {",", "}"},
    "Q": {",", "}"},
}

table = defaultdict(list)
for left, alternatives in grammar.items():
    for right in alternatives:
        f = first_of_sequence(right, first)
        for terminal in f - {EPS}:
            table[(left, terminal)].append(right)
        if EPS in f:
            for terminal in follow[left]:
                table[(left, terminal)].append(right)

assert len(table[("Q", ",")]) == 2
print("NFA trace:", [sorted(item) for item in trace])
print("FIRST:", first)
print("FOLLOW:", follow)
print("Conflict M[Q, ',']:", table[("Q", ",")])
