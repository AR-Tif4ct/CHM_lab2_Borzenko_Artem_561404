import math

class FunctionTracker:
  """
    1. считает реальное количество вызовов функции (self.nf).
    2. кэширует уже посчитанные точки в словарь self.cache
    3. следит за бюджетом
  """

  def __init__(self, function, budget=None):
    self.func = function
    self.budget = budget
    self.cache = {}  #{x: f(x)}
    self.nf = 0

  def __call__(self, x):
    x = float(x)

    if x in self.cache:
      return self.cache[x]

    if self.budget is not None and self.nf >= self.budget:
      raise StopIteration("бюджет исчерпан")

    value = float(self.func(x))
    self.cache[x] = value
    self.nf += 1
    return value


def _build_result(tracker, a, b, history, stop_reason):
  x_hat = 0.5 * (a + b)
  f_hat = None

  if x_hat in tracker.cache:
    f_hat = tracker.cache[x_hat]
  else:
    try:
      f_hat = tracker(x_hat)
    except StopIteration:
      if stop_reason == "достигнута необходимая точность":
        stop_reason = "бюджет исчерпан перед последним замером"

  return {
      "x_hat": x_hat,
      "f_hat": f_hat,
      "interval": (a, b),
      "length": b - a,
      "iterations": len(history),
      "Nf": tracker.nf,
      "stop_reason": stop_reason,
      "history": history,
  }

def grid_search(funcion, a, b, eps_x=1e-4, budget=None, max_evals=10 ** 5):
    tracker = FunctionTracker(funcion, budget=budget)
    history = []

    try:
        tracker(a)
        tracker(b)
    except StopIteration:
        return _build_result(tracker, a, b, history, "бюджет исчерпан")

    L0 = b - a
    if L0 <= 2 * eps_x:
        return _build_result(tracker, a, b, history, "достигнута необходимая точность")

    if budget is not None:
        if budget <= 3:
            return _build_result(tracker, a, b, history, "бюджет исчерпан")

        K = budget - 2

    else:
        K = math.ceil(L0 / eps_x) #L0/K = 2eps_x, следовательно, K >= L0/eps_x
        '''
        #если math нельзя, то это:
        K = int(L0 / eps_x)
        if K * eps_x < L0: K += 1
        '''

        if K + 1 > max_evals:
          return {
              "x_hat": None,
              "f_hat": None,
              "interval": (a, b),
              "length": L0,
              "iterations": 0,
              "Nf": K + 1,
              "stop_reason": "превышен лимит",
              "history": [],
          }

    step = L0 / K
    xs = [a + i * step for i in range(K)] + [b]
    values = []
    if budget is None: stop_reason = "достигнута необходимая точность"
    else: stop_reason = "бюджет исчерпан"

    for i, x in enumerate(xs):
        try:
          y = tracker(x)
          values.append(y)
          history.append({"iter": i, "a": a, "b": b, "x": x, "f": y})
        except StopIteration:
          stop_reason = "бюджет исчерпан"
          break

    if len(values) <= 2:
        return _build_result(tracker, a, b, history, "бюджет исчерпан")

    best_index = min(range(len(values)), key=lambda i: values[i])
    left_index = max(0, best_index - 1)
    right_index = min(len(values) - 1, best_index + 1)

    return _build_result(tracker, xs[left_index], xs[right_index], history, stop_reason)



def dichotomy(function, a, b, eps_x=1e-4, delta=None, budget=None):
    tracker = FunctionTracker(function, budget=budget)
    history = []

    if delta is None: delta = 0.25 * eps_x

    try:
        tracker(a)
        tracker(b)
    except StopIteration:
        return _build_result(tracker, a, b, history, "бюджет исчерпан")

    k = 0
    while True:
        L0 = b - a
        if L0 <= 2 * eps_x:
            return _build_result(tracker, a, b, history, "достигнута необходимая точность")
        if 2 * delta >= L0:
            return _build_result(tracker, a, b, history, "ограничение по дельте")

        mid = 0.5 * (a + b)
        c = mid - delta
        d = mid + delta

        if c <= a or d >= b or c >= d:
            return _build_result(tracker, a, b, history, "предел точности округления")

        needed = (0 if c in tracker.cache else 1) + (0 if d in tracker.cache else 1)
        if budget is not None and (tracker.nf + needed >= budget):
            return _build_result(tracker, a, b, history, "бюджет исчерпан")

        fc = tracker(c)
        fd = tracker(d)
        history.append({"iter": k, "a": a, "b": b, "c": c, "d": d, "fc": fc, "fd": fd})

        if fc <= fd: b = d
        else: a = c
        k += 1



def golden_ratio(function, a, b, eps_x=1e-4, budget=None):
    tracker = FunctionTracker(function, budget=budget)
    history = []
    coef = ((5.0 ** 0.5) - 1.0) / 2.0

    try:
        tracker(a)
        tracker(b)
    except StopIteration:
        return _build_result(tracker, a, b, history, "бюджет исчерпан")

    L0 = b - a
    if L0 <= 2 * eps_x:
        return _build_result(tracker, a, b, history, "достигнута необходимая точность")

    c = b - coef * (b - a)
    d = a + coef * (b - a)
    k = 0

    while b - a > 2 * eps_x:
        if c <= a or d >= b or c >= d:
            return _build_result(tracker, a, b, history, "предел точности округления")

        needed = (0 if c in tracker.cache else 1) + (0 if d in tracker.cache else 1)
        if budget is not None and (tracker.nf + needed > budget - 1):
            return _build_result(tracker, a, b, history, "бюджет исчерпан")

        fc = tracker(c)
        fd = tracker(d)
        history.append(
            {"iter": k, "a": a, "b": b, "c": c, "d": d, "fc": fc, "fd": fd}
        )

        if fc <= fd:
            b = d
            d = c
            c = b - coef * (b - a)
        else:
            a = c
            c = d
            d = a + coef * (b - a)
        k += 1

    return _build_result(tracker, a, b, history, "достигнута необходимая точность")


def fibonacci(function, a, b, eps_x=1e-4, budget=None, delta_ratio=0.05):
    tracker = FunctionTracker(function, budget=budget)
    history = []
    try:
        tracker(a)
        tracker(b)
    except StopIteration:
        return _build_result(tracker, a, b, history, "бюджет исчерпан")

    L0 = b - a
    if L0 <= 2 * eps_x:
        return _build_result(tracker, a, b, history, "достигнута необходимая точность")

    Fibonacci_nums = [1, 1]
    if budget is not None:
        m = max(2, budget - 2)

        while len(Fibonacci_nums) <= m:
          Fibonacci_nums.append(Fibonacci_nums[-1] + Fibonacci_nums[-2])

    else:
        target = L0 / (2 * eps_x)

        while Fibonacci_nums[-1] < target:
            Fibonacci_nums.append(Fibonacci_nums[-1] + Fibonacci_nums[-2])
        m = len(Fibonacci_nums) - 1

    c = a + (Fibonacci_nums[m - 2] / Fibonacci_nums[m]) * (b - a) if m >= 2 else 0.5 * (a + b)
    d = a + (Fibonacci_nums[m - 1] / Fibonacci_nums[m]) * (b - a) if m >= 2 else 0.5 * (a + b)

    for k in range(m - 1):
        if budget is None and (b - a <= 2 * eps_x):
            return _build_result(tracker, a, b, history, "достигнута необходимая точность")

        if k == m - 2:
          mid = 0.5 * (a + b)
          eps_last = min(eps_x * delta_ratio, 0.01 * (b - a))
          c = mid - eps_last
          d = mid + eps_last

        if c <= a or d >= b or c >= d:
          return _build_result(tracker, a, b, history, "предел точности округления")

        needed = (0 if c in tracker.cache else 1) + (0 if d in tracker.cache else 1)
        if budget is not None and (tracker.nf + needed > budget - 1):
          return _build_result(tracker, a, b, history, "бюджет исчерпан")

        fc = tracker(c)
        fd = tracker(d)
        history.append({"iter": k, "a": a, "b": b, "c": c, "d": d, "fc": fc, "fd": fd})

        if fc <= fd:
          b = d
          if k < m - 3:
            d = c
            c = a + (Fibonacci_nums[m - k - 3] / Fibonacci_nums[m - k - 1]) * (b - a)
        else:
          a = c
          if k < m - 3:
            c = d
            d = a + (Fibonacci_nums[m - k - 2] / Fibonacci_nums[m - k - 1]) * (b - a)

    if b - a <= 2 * eps_x:
        stop_reason = "достигнута необходимая точность"
    elif budget is not None:
        stop_reason = "бюджет исчерпан"
    else:
        stop_reason = "выполнены все шаги"

    return _build_result(tracker, a, b, history, stop_reason)

