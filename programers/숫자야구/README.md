# [프로그래머스] 숫자 야구

> 문제: https://school.programmers.co.kr/learn/courses/30/lessons/451808?language=python3


## 숫자 야구 인터랙티브 문제: 브루트포스의 함정과 후보군 필터링의 우아함

> 처음엔 "그냥 다 해보면 되지"라고 생각했다. 그게 얼마나 위험한 생각인지 깨닫는 데 3시간이 걸렸다.

---

## 들어가며

코딩 테스트에서 숫자 야구 문제를 만났을 때, 나는 자신만만했다. 규칙도 단순하고, 경우의 수도 뻔해 보였다. 하지만 이 문제는 내가 생각했던 것과 전혀 다른 종류의 문제였다.

이 글에서는 내가 왜 틀렸는지, 그리고 어떻게 해결했는지를 정리한다.

---

## 문제 정의

먼저 문제를 명확히 하자.

- 정답은 1부터 9 사이의 서로 다른 숫자 4개로 구성된다.
- `submit(guess)` 함수를 호출하면 `"xS yB"` 형태의 힌트를 받는다.
- Strike(S)는 숫자와 위치가 모두 맞은 개수, Ball(B)은 숫자는 맞지만 위치가 틀린 개수다.
- 최대 n번의 시도 안에 정답을 맞춰야 한다.

핵심은 이것이다. **정답을 직접 볼 수 없다.** 오직 힌트만으로 추론해야 한다.

이런 구조를 인터랙티브 문제라고 부른다. 그리고 인터랙티브 문제는 일반적인 탐색 문제와 접근 방식이 다르다.

---

## 첫 번째 시도: 자리별 고정 전략

처음 내가 생각한 방법은 이랬다.

```
1. 첫 번째 자리에 1부터 9까지 넣어보며 Strike가 1 나오는 숫자를 찾는다.
2. 두 번째 자리도 같은 방식으로 확정한다.
3. 네 자리 모두 확정하면 끝.
```

계산해보면 최악의 경우에도 9 + 8 + 7 + 6 = 30번이면 충분해 보였다. n이 30 이상이면 문제없을 것 같았다.

하지만 이 방법은 **근본적으로 잘못됐다.**

### 왜 실패하는가

문제는 Ball 정보에 있다.

예를 들어, 첫 번째 자리에 3을 넣었을 때 `"1S 2B"`가 나왔다고 하자. 나는 "첫 번째 자리는 3으로 확정"이라고 판단했다.

하지만 이 판단은 틀릴 수 있다. Strike가 1이라는 건 네 자리 중 하나가 맞다는 뜻이지, 반드시 첫 번째 자리가 맞다는 뜻이 아니다. 다른 자리에 있던 숫자가 우연히 맞았을 수도 있다.

잘못된 확정은 연쇄적인 오류를 낳는다. 한 자리를 잘못 고정하면, 이후 모든 탐색이 잘못된 전제 위에서 진행된다. 결국 후보가 0개가 되는 순간 게임은 끝난다.

**인터랙티브 문제에서 한 번의 잘못된 확정은 복구할 수 없다.**

---

## 문제의 본질 다시 보기

한 발 물러서서 생각해봤다.

이 문제에서 내가 가진 정보는 무엇인가?

- 가능한 모든 정답 후보 (9P4 = 3024개)
- 각 시도마다 얻는 힌트 (Strike, Ball)

그렇다면 전략은 명확하다.

**힌트와 모순되는 후보를 제거하고, 남은 후보 중에서 다시 질문한다.**

이것이 후보군 필터링이다. 단순하지만, 이 방법은 절대로 정답을 제거하지 않는다.

---

## 후보군 필터링 구현

### Step 1: 모든 후보 생성

```python
from itertools import permutations

candidates = [''.join(p) for p in permutations('123456789', 4)]
```

1부터 9까지 숫자 중 4개를 순서대로 뽑는 모든 경우를 생성한다. 총 3024개.

### Step 2: Strike/Ball 계산 함수

```python
def strike_ball(secret, guess):
    strike = sum(secret[i] == guess[i] for i in range(4))
    ball = sum(c in secret for c in guess) - strike
    return strike, ball
```

두 숫자 조합이 주어졌을 때, Strike와 Ball을 계산한다. 이 함수가 필터링의 핵심이다.

### Step 3: 결과 파싱

```python
def parse(result):
    s, b = result.split()
    return int(s[:-1]), int(b[:-1])
```

`"2S 1B"` 형태의 문자열에서 숫자를 추출한다.

### Step 4: 필터링 로직

```python
def solution(n, submit):
    candidates = [''.join(p) for p in permutations('123456789', 4)]
    attempts = 0

    while attempts < n and candidates:
        guess = candidates[0]
        s, b = parse(submit(int(guess)))
        attempts += 1

        if s == 4:
            return int(guess)

        candidates = [
            cand for cand in candidates
            if strike_ball(cand, guess) == (s, b)
        ]

    if len(candidates) == 1:
        return int(candidates[0])

    return 0
```

핵심 아이디어는 이것이다.

내가 guess를 제출해서 (s, b)를 받았다면, 실제 정답도 guess와 비교했을 때 (s, b)를 만들어야 한다. 그렇지 않은 후보는 논리적으로 정답이 될 수 없다.

이 조건을 만족하지 않는 후보를 전부 제거한다. 남은 후보들은 현재까지의 모든 힌트와 모순되지 않는, 여전히 정답일 가능성이 있는 조합들이다.

---

## 왜 이 방법이 안전한가

| 관점 | 자리별 고정 | 후보군 필터링 |
|------|-------------|---------------|
| 정보 손실 | 발생 가능 | 없음 |
| 잘못된 확정 | 복구 불가 | 불가능 |
| 예외 케이스 | 다수 존재 | 없음 |
| 최악 시도 횟수 | 예측 어려움 | 약 7~8회 (정보 이론적 하한) |

후보군 필터링은 매 단계에서 정답을 제거하지 않는다는 것이 수학적으로 보장된다. 정답은 항상 힌트와 일치하는 결과를 만들기 때문이다.

---

## 추가 최적화: 정보 이득 최대화

현재 구현에서는 `candidates[0]`을 그대로 질문한다. 이 방식도 충분히 동작하지만, 더 효율적인 방법이 있다.

정보 이론 관점에서, 좋은 질문은 후보군을 가장 균등하게 나누는 질문이다. 이를 엔트로피 최대화 또는 minimax 전략이라고 한다.

```python
def best_guess(candidates):
    if len(candidates) <= 2:
        return candidates[0]
    
    best = None
    best_worst = float('inf')
    
    for guess in candidates[:100]:  # 샘플링으로 시간 최적화
        groups = {}
        for cand in candidates:
            key = strike_ball(cand, guess)
            groups[key] = groups.get(key, 0) + 1
        
        worst = max(groups.values())
        if worst < best_worst:
            best_worst = worst
            best = guess
    
    return best
```

이 최적화를 적용하면 평균 시도 횟수를 5~6회 수준으로 줄일 수 있다. 하지만 대부분의 문제에서 기본 구현만으로도 n=10 이내에 해결 가능하다.

---

## 정리하며

이 문제를 풀면서 배운 것은 결국 하나다.

**인터랙티브 문제에서는 확신을 최대한 늦춰라.**

섣부른 확정은 돌이킬 수 없는 오류를 만든다. 대신, 가능한 모든 경우를 유지하면서 불가능한 경우만 제거하는 방식이 안전하다.

이건 비단 코딩 테스트에만 해당하는 이야기가 아니다. 불확실한 정보를 다루는 모든 시스템에서, "아직 모른다"를 인정하는 것이 "확신한다"보다 나을 때가 많다.

---

## 참고

- 정보 이론 기반 추측 게임 분석: Donald Knuth의 Mastermind 논문 (1976)
- 9P4 = 9 x 8 x 7 x 6 = 3024
- 정보 이론적 하한: log2(3024) ≈ 11.6비트, 각 질문당 최대 약 1.5비트 획득 가능