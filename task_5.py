import os
import matplotlib.pyplot as graphs
from functions_realization_2 import dichotomy, fibonacci, golden_ratio, grid_search

os.makedirs("output", exist_ok=True)

non_unimodal_function = lambda x: min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)
global_min_x = 1.2
global_min_f = 0.0
tolerance_x = 1e-4

# Строим график функции g(x) на отрезке [-2.5, 2.0]
x_points = [-2.5 + i * (4.5 / 500) for i in range(501)]
y_points = [non_unimodal_function(x) for x in x_points]

layout, axis = graphs.subplots(figsize=(8.5, 4.5))
axis.plot(
    x_points,
    y_points,
    label="$g(x) = \\min\\{(x-1.2)^2, (x+0.8)^2 + 0.15\\}$",
    lw=2,
)
axis.axvline(0.5, color="red", linestyle="--", label="Левая граница [0.5, 2]")
axis.axvline(
    0.1625, color="gray", linestyle=":", label="Точка излома (горб) x = 0.1625"
)
axis.scatter(
    [1.2, -0.8],
    [0.0, 0.15],
    color=["green", "orange"],
    zorder=5,
    label="Минимумы: глоб. (1.2) и лок. (-0.8)",
)
axis.set_title("График функции $g(x)$ и нарушение унимодальности")
axis.set_xlabel("$x$")
axis.set_ylabel("$g(x)$")
axis.grid(True, linestyle="--", alpha=0.6)
axis.legend()

layout.tight_layout()
layout.savefig("output/task5_nonunimodal.png", dpi=200)
graphs.close()
print("График сохранён: output/task5_nonunimodal.png")

methods_list = [
    ("Сеточный поиск", grid_search),
    ("Дихотомия", dichotomy),
    ("Золотое сечение", golden_ratio),
    ("Фибоначчи", fibonacci),
]

test_segments = [
    ("[-2, 2] (неунимодальный)", -2.0, 2.0),
    ("[0.5, 2] (унимодальный)", 0.5, 2.0),
    ("[-2.5, 1.5] (сдвинутый, неунимодальный)", -2.5, 1.5),
]

for segment_name, left_bound, right_bound in test_segments:
    print(f"\n=== Отрезок {segment_name} ===")
    for method_name, method_func in methods_list:
        result = method_func(
            non_unimodal_function, left_bound, right_bound, eps_x=tolerance_x
        )
        error_x = abs(result["x_hat"] - global_min_x)
        error_f = result["f_hat"] - global_min_f
        print(
            f"  {method_name:16s} | Nf={result['Nf']:4d} |"
            f" x_hat={result['x_hat']:9.5f} | L={result['length']:.2e} |"
            f" Ex={error_x:.2e} | Ef={error_f:.2e}"
        )

        for step in result["history"]:
            if not (step["a"] <= global_min_x <= step["b"]):
                print(
                    f"    -> ПОТЕРЯ x*=1.2 на шаге {step['iter']}: текущий интервал"
                    f" [{step['a']:.4f}, {step['b']:.4f}]"
                )
                break
print("\n=== История первых шагов на [-2, 2] ===")
for method_name, method_func in [
    ("Дихотомия", dichotomy),
    ("Золотое сечение", golden_ratio),
    ("Фибоначчи", fibonacci),
]:
  res = method_func(non_unimodal_function, -2.0, 2.0, eps_x=1e-4)
  print(f"\n{method_name}:")
  for step in res["history"][:3]:
      print(
        f"  Шаг {step['iter']}: [{step['a']:.4f}, {step['b']:.4f}] |"
        f" c={step['c']:.4f} (g={step['fc']:.4f}), d={step['d']:.4f}"
        f" (g={step['fd']:.4f})"
        )
