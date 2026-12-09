import csv
import os
import matplotlib.pyplot as plt
from functions_realization_2 import dichotomy, fibonacci, golden_ratio, grid_search

os.makedirs("output", exist_ok=True)

c_value = 0.37
r_value = 0.4



functions = {
    #     (func,     f*,      Ex)
    "f1": (lambda x: x, -2.0, lambda x: abs(x - (-2.0))),
    "f2": (lambda x: -x, -2.0, lambda x: abs(x - 2.0)),
    "f3": (lambda x: (x - c_value) ** 2, 0.0, lambda x: abs(x - c_value)),
    "f4": (lambda x: abs(x - c_value), 0.0, lambda x: abs(x - c_value)),
    "f5": (lambda x: (x - c_value) ** 4, 0.0, lambda x: abs(x - c_value)),
    # Для f6 множество минимумов — отрезок [c - r, c + r]
    "f6": (
        lambda x: (max(abs(x - c_value) - r_value, 0.0)) ** 2,
        0.0,
        lambda x: max(0.0, abs(x - c_value) - r_value),
    ),
}

methods_list = [
    ("Сеточный поиск", lambda f, a, b, eps, budget: grid_search(f, a, b, eps, budget=budget)),
    ("Дихотомия", lambda f, a, b, eps, budget: dichotomy(f, a, b, eps, budget=budget)),
    ("Золотое сечение", lambda f, a, b, eps, budget: golden_ratio(f, a, b, eps, budget=budget),
    ),
    ("Фибоначчи", lambda f, a, b, eps, budget: fibonacci(f, a, b, eps, budget=budget)),
]


def format(val):
    if val is None or val == "-":
        return "-"
    if isinstance(val, float):
        return f"{val:.4e}"
    return val


def save_csv(filename, headers, rows):
    with open(filename, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(headers)
        for row in rows:
            writer.writerow([format(val) for val in row])

# 4.1: f0(x) = 1 и (x - 2)^2 при eps_x = 1e-4
headers_edge = [
    "func",
    "method",
    "eps_x",
    "Nf",
    "iters",
    "length",
    "x_mid",
    "error_x",
    "error_f",
    "stop_reason",
]
rows_edge = []

edge_cases = [
    ("f0(x)=1", lambda x: 1.0, 1.0, lambda x: 0.0),
    ("(x-2)^2", lambda x: (x - 2.0) ** 2, 0.0, lambda x: abs(x - 2.0)),
]

for function_name, f, f_star, dist_fn in edge_cases:
    for method_name, method_func in methods_list:
        result = method_func(f, -2.0, 2.0, 1e-4, None)
        rows_edge.append([
            function_name,
            method_name,
            1e-4,
            result["Nf"],
            result["iterations"],
            result["length"],
            result["x_hat"],
            dist_fn(result["x_hat"]),
            result["f_hat"] - f_star,
            result["stop_reason"]])

save_csv("output/task4_edge.csv", headers_edge, rows_edge)
print("Сохранено: output/task4_edge.csv")

# 4.2. eps_x = 1e-2, 1e-4, 1e-6
headers_tolerance = [
    "func",
    "method",
    "eps_x",
    "Nf",
    "iters",
    "length",
    "x_mid",
    "error_x",
    "error_f",
    "stop_reason"]
rows_tolerance = []
tolerance_data = []  # числа без строк для построения графиков

for function_name, (f, f_star, dist_fn) in functions.items():
    for eps in [1e-2, 1e-4, 1e-6]:
        for method_name, method_func in methods_list:
            result = method_func(f, -2.0, 2.0, eps, None)

            if result["x_hat"] is not None:
                Ex = dist_fn(result["x_hat"])
                Ef = result["f_hat"] - f_star
            else:
                Ex, Ef = None, None

            row_dict = {
                "func": function_name,
                "method": method_name,
                "eps_x": eps,
                "Nf": result["Nf"],
                "iters": result["iterations"],
                "length": result["length"],
                "x_mid": result["x_hat"],
                "error_x": Ex,
                "error_f": Ef,
                "stop_reason": result["stop_reason"],
            }
            tolerance_data.append(row_dict)
            rows_tolerance.append(list(row_dict.values()))

save_csv("output/task4_tolerance.csv", headers_tolerance, rows_tolerance)
print("Сохранено: output/task4_tolerance.csv")

# 4.3 N = 10, 20, 40 на f3 и f6
headers_budget = [
    "func",
    "method",
    "budget",
    "Nf",
    "iters",
    "length",
    "x_mid",
    "error_x",
    "error_f",
    "stop_reason",
]
rows_budget = []
budget_data = []

for function_name in ["f3", "f6"]:
    f, f_star, dist_fn = functions[function_name]
    for budget in (10, 20, 40):
        for method_name, method_func in methods_list:
            result = method_func(f, -2.0, 2.0, 1e-12, budget) #eps_x=1e-12, чтобы 100% исчерпать бюджет
            Ex = dist_fn(result["x_hat"])
            f_value = result["f_hat"] if result["f_hat"] is not None else f(result["x_hat"])#возвращает None, если бюджет всё-таки исчерпался на финальном замере
            Ef = f_value - f_star

            row_dict = {
                "func": function_name,
                "method": method_name,
                "budget": budget,
                "Nf": result["Nf"],
                "iters": result["iterations"],
                "length": result["length"],
                "x_mid": result["x_hat"],
                "error_x": Ex,
                "error_f": Ef,
                "stop_reason": result["stop_reason"],
                  }
            budget_data.append(row_dict)
            rows_budget.append(list(row_dict.values()))

save_csv("output/task4_budget.csv", headers_budget, rows_budget)
print("Сохранено: output/task4_budget.csv")


# 4.4. графики по f3, f5, f6
funcs_for_plots = ["f3", "f5", "f6"]
method_names = ["Сеточный поиск", "Дихотомия", "Золотое сечение", "Фибоначчи"]

# График 1: Nf от точности eps_x
layout, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for index, function_name in enumerate(funcs_for_plots):
    for method_name in method_names:
        method_rows = [
            r for r in tolerance_data
            if r["func"] == function_name
            and r["method"] == method_name
            and r["x_mid"] is not None
        ]
        axes[index].loglog(
            [p["eps_x"] for p in method_rows],
            [p["Nf"] for p in method_rows],
            marker="o",
            label=method_name,
        )
    axes[index].invert_xaxis()
    axes[index].set_title(f"{function_name}: затраты $N_f$ от $\\varepsilon_x$")
    axes[index].set_xlabel("Точность $\\varepsilon_x$")
    axes[index].set_ylabel("Число вызовов $N_f$")
    axes[index].grid(True, which="both", ls="--", alpha=0.6)
    axes[index].legend()
layout.tight_layout()
layout.savefig("output/task4_nf_vs_eps.png", dpi=200)
plt.close()

# График 2: длина от Nf
layout, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for index, function_name in enumerate(funcs_for_plots):
    for method_name in method_names:
        method_rows = [
            r
            for r in tolerance_data
            if r["func"] == function_name
            and r["method"] == method_name
            and r["x_mid"] is not None
        ]
        axes[index].loglog(
            [p["Nf"] for p in method_rows],
            [p["length"] for p in method_rows],
            marker="s",
            label=method_name,
        )
        axes[index].set_title(f"{function_name}: длина интервала от $N_f$")
        axes[index].set_xlabel("Число вызовов $N_f$")
        axes[index].set_ylabel("Длина интервала $L$")
        axes[index].grid(True, which="both", ls="--", alpha=0.6)
        axes[index].legend()
layout.tight_layout()
layout.savefig("output/task4_length_vs_nf.png", dpi=200)
plt.close()

# График 3: Ex и Ef от Nf
layout, axes = plt.subplots(2, 3, figsize=(15, 8))
for index, function_name in enumerate(funcs_for_plots):
    for method_name in method_names:
        method_rows = [
            r
            for r in tolerance_data
            if r["func"] == function_name
            and r["method"] == method_name
            and r["x_mid"] is not None
        ]
        #1e-18, чтобы логарифмический график не падал на нулях у f6
        axes[0, index].loglog(
            [p["Nf"] for p in method_rows],
            [max(p["error_x"], 1e-18) for p in method_rows],
            marker="o",
            label=method_name,
        )
        axes[1, index].loglog(
            [p["Nf"] for p in method_rows],
            [max(p["error_f"], 1e-30) for p in method_rows],
            marker="^",
            label=method_name,
        )
    axes[0, index].set_title(f"{function_name}: ошибка $E_x$ от $N_f$")
    axes[0, index].set_ylabel("$E_x$")
    axes[0, index].grid(True, which="both", ls="--", alpha=0.6)
    axes[0, index].legend()

    axes[1, index].set_title(f"{function_name}: ошибка $E_f$ от $N_f$")
    axes[1, index].set_xlabel("Число вызовов $N_f$")
    axes[1, index].set_ylabel("$E_f$")
    axes[1, index].grid(True, which="both", ls="--", alpha=0.6)
    axes[1, index].legend()
layout.tight_layout()
layout.savefig("output/task4_errors_vs_nf.png", dpi=200)
plt.close()

# График 4: Сравнение f3 и f6 при ограниченном бюджете
layout, axes = plt.subplots(1, 2, figsize=(12, 4.5))
for index, function_name in enumerate(["f3", "f6"]):
    for method_name in method_names:
        method_rows = [r for r in budget_data if r["func"] == function_name and r["method"] == method_name]
        axes[index].semilogy(
            [point_row["Nf"] for point_row in method_rows],
            [max(p["error_x"], 1e-18) for p in method_rows],
             marker="o",
            label=method_name,
        )
    axes[index].set_title(f"Бюджет ({function_name}): ошибка $E_x$ от $N_f$")
    axes[index].set_xlabel("Число вызовов $N_f$")
    axes[index].set_ylabel("Ошибка $E_x$")
    axes[index].grid(True, which="both", ls="--", alpha=0.6)
    axes[index].legend()
layout.tight_layout()
layout.savefig("output/task4_budget.png", dpi=200)
plt.close()

print("Все 4 графика в папке output")
