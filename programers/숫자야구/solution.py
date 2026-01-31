from itertools import permutations

def parse(res):
    s, b = res.split()
    return int(s[:-1]), int(b[:-1])

def solution(n, submit):
    attempts = 0

    # 모든 가능한 후보 (서로 다른 4자리, 1~9)
    candidates = [
        ''.join(p)
        for p in permutations('123456789', 4)
    ]

    while len(candidates) > 1 and attempts < n:
        guess = candidates[0]
        s, b = parse(submit(int(guess)))
        attempts += 1

        new_candidates = []
        for cand in candidates:
            ss = sum(guess[i] == cand[i] for i in range(4))
            bb = sum(c in guess for c in cand) - ss
            if ss == s and bb == b:
                new_candidates.append(cand)

        candidates = new_candidates

    return int(candidates[0])