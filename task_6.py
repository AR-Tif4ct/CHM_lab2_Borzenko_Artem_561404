from functions_realization_2 import golden_ratio

center_point = 0.37
tolerance_x = 1e-6

test_functions = [
    ("f3(x) = (x - c)^2", lambda x: (x - center_point) ** 2),
    ("f5(x) = (x - c)^4", lambda x: (x - center_point) ** 4),
]

scale_A_list = [1e-12, 1.0, 1e12]
shift_B_list = [0.0, 1e16]

for function_name, base_function in test_functions:
    print(f"\n=======================================================")
    print(f"Функция {function_name}:")
    baseline = golden_ratio(base_function, -2.0, 2.0, eps_x=tolerance_x)
    base_comparisons = [
      step["fc"] <= step["fd"] for step in baseline["history"]
    ]
    for scale_A in scale_A_list:
        for shift_B in shift_B_list:
            scaled_function = (
                lambda x, A=scale_A, B=shift_B, f=base_function: A * f(x) + B
            )
            result = golden_ratio(scaled_function, -2.0, 2.0, eps_x=tolerance_x)

            error_x = abs(result["x_hat"] - center_point)
            error_f_original = base_function(result["x_hat"]) - 0.0
            error_f_scaled = (result["f_hat"] - shift_B) / scale_A

            a_fin, b_fin = result["interval"]
            print(
              f"A={scale_A:6.0e}, B={shift_B:6.0e} | Nf={result['Nf']:2d} |"
              f" x_hat={result['x_hat']:11.8f} | [{a_fin:.6f}, {b_fin:.6f}] |"
              f" L={result['length']:.2e} | Ex={error_x:.2e} |"
              f" Ef_orig={error_f_original:.2e} | Ef_scaled={error_f_scaled:.2e}"
            )

            for idx, step in enumerate(result["history"]):
                current_cmp = step["fc"] <= step["fd"]
                if idx < len(base_comparisons) and current_cmp != base_comparisons[idx]:
                    true_cmp = base_function(step["c"]) <= base_function(step["d"])
                    print(
                        f"   -> СБОЙ СРАВНЕНИЯ на шаге {step['iter']}: c={step['c']:.6f},"
                        f" d={step['d']:.6f} | сдвинутая: fc={step['fc']:.6e} <="
                        f" fd={step['fd']:.6e} ({current_cmp}), без сдвига: {true_cmp}"
                    )
                    break
