"""Exhaustive eight-cycle ready/valid monitor comparison. Python 3, no dependencies."""
from itertools import product

def compare(cycles=8):
    counts = [0, 0, 0]
    for ready in product((0, 1), repeat=cycles):
        # Always valid. Consecutive transactions can carry the same value.
        payload = (0x35, 0x35, 0x36)
        source_index = 0
        accepted = []
        every_valid = []
        suppress_repeats = []
        for can_accept in ready:
            word = payload[source_index % len(payload)]
            every_valid.append(word)
            if can_accept:
                accepted.append(word)
                source_index += 1
                if not suppress_repeats or suppress_repeats[-1] != word:
                    suppress_repeats.append(word)
        counts[0] += 1
        counts[1] += every_valid != accepted
        counts[2] += suppress_repeats != accepted
    return tuple(counts)

if __name__ == '__main__':
    print(compare())
