import os
import matplotlib.pyplot as graphs
from functions_realization_2 import dichotomy, fibonacci, golden_ratio

os.makedirs("output", exist_ok=True)

#f(x) = (x - 0.37)^2, [a, b] = [-2, 2]
fx = lambda x: (x - 0.37) ** 2
a = -2.0
b = 2.0
eps_x = 1e-4

res_dich = dichotomy(fx, a, b, eps_x=eps_x, delta=1e-5)
res_gold = golden_ratio(fx, a, b, eps_x=eps_x)
res_fib = fibonacci(fx, a, b, eps_x=eps_x)


def plot_method(res, title, filename):
    left_list = [step["b"] - step["a"] for step in res["history"]] + [res["length"]]
    right_list = [left_list[i + 1] / left_list[i] for i in range(len(left_list) - 1)]

    layout, (ax1, ax2) = graphs.subplots(1, 2, figsize=(12, 4.5))

    # Левый график: длина интервала L_k в логарифмическом масштабе
    ax1.semilogy(range(len(left_list)), left_list, "o-", color="blue", markersize=4)
    ax1.set_title(f"{title}: длина интервала $L_k$")
    ax1.set_xlabel("Итерация $k$")
    ax1.set_ylabel("$L_k$ (лог. шкала)")
    ax1.grid(True, which="both", linestyle="--", alpha=0.6)

    # Правый график: коэффициент сокращения r_k = L_{k+1} / L_k
    ax2.plot(range(len(right_list)), right_list, "o-", color="red", markersize=4)
    ax2.set_title(f"{title}: коэффициент сокращения $r_k$")
    ax2.set_xlabel("Итерация $k$")
    ax2.set_ylabel("$r_k = L_{k+1} / L_k$")
    ax2.set_ylim(0.48, 0.70)
    ax2.grid(True, linestyle="--", alpha=0.8)

    layout.tight_layout()
    layout.savefig(f"output/{filename}", dpi=200)
    graphs.close()
    print(
      f"Сохранено: output/{filename} | итераций: {res['iterations']}, Nf:"
      f" {res['Nf']}"
    )


if __name__ == "__main__":
  plot_method(res_dich, "Метод дихотомии", "task3_dichotomy.png")
  plot_method(res_gold, "Метод золотого сечения", "task3_golden.png")
  plot_method(res_fib, "Метод Фибоначчи", "task3_fibonacci.png")
