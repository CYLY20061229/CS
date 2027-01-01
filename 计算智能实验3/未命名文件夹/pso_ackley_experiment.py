"""粒子群算法求解 Ackley 函数，并完成参数对比实验。

运行示例：
    python pso_ackley_experiment.py
    python pso_ackley_experiment.py --dimension 10 --runs 20

依赖：numpy、Pillow
"""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class PSOConfig:
    name: str
    particles: int = 40
    iterations: int = 500
    inertia: float = 0.7
    c1: float = 1.5
    c2: float = 1.5


def ackley(x: np.ndarray) -> np.ndarray:
    """计算 Ackley 函数值；x 的最后一个轴表示维度。"""
    mean_square = np.mean(x * x, axis=-1)
    mean_cosine = np.mean(np.cos(2.0 * np.pi * x), axis=-1)
    return (
        -20.0 * np.exp(-0.2 * np.sqrt(mean_square))
        - np.exp(mean_cosine)
        + 20.0
        + math.e
    )


def particle_swarm_optimize(
    dimension: int,
    config: PSOConfig,
    seed: int,
    lower: float = -32.768,
    upper: float = 32.768,
) -> tuple[float, np.ndarray, np.ndarray]:
    """执行一次 PSO，返回最优函数值、最优位置和收敛历史。"""
    rng = np.random.default_rng(seed)
    shape = (config.particles, dimension)
    positions = rng.uniform(lower, upper, size=shape)

    velocity_limit = 0.2 * (upper - lower)
    velocities = rng.uniform(-velocity_limit, velocity_limit, size=shape)

    personal_best_positions = positions.copy()
    personal_best_values = ackley(positions)
    best_index = int(np.argmin(personal_best_values))
    global_best_position = personal_best_positions[best_index].copy()
    global_best_value = float(personal_best_values[best_index])
    history = np.empty(config.iterations + 1, dtype=float)
    history[0] = global_best_value

    for step in range(1, config.iterations + 1):
        r1 = rng.random(shape)
        r2 = rng.random(shape)
        velocities = (
            config.inertia * velocities
            + config.c1 * r1 * (personal_best_positions - positions)
            + config.c2 * r2 * (global_best_position - positions)
        )
        velocities = np.clip(velocities, -velocity_limit, velocity_limit)
        positions = np.clip(positions + velocities, lower, upper)

        values = ackley(positions)
        improved = values < personal_best_values
        personal_best_positions[improved] = positions[improved]
        personal_best_values[improved] = values[improved]

        best_index = int(np.argmin(personal_best_values))
        candidate = float(personal_best_values[best_index])
        if candidate < global_best_value:
            global_best_value = candidate
            global_best_position = personal_best_positions[best_index].copy()
        history[step] = global_best_value

    return global_best_value, global_best_position, history


def experiment_configs(iterations: int) -> list[PSOConfig]:
    """单因素为主的参数组合；B 为基准组。"""
    baseline = PSOConfig("B_baseline", iterations=iterations)
    return [
        replace(baseline, name="S20", particles=20),
        baseline,
        replace(baseline, name="S80", particles=80),
        replace(baseline, name="W04", inertia=0.4),
        replace(baseline, name="W09", inertia=0.9),
        replace(baseline, name="C20_05", c1=2.0, c2=0.5),
        replace(baseline, name="C05_20", c1=0.5, c2=2.0),
        replace(baseline, name="C20_20", c1=2.0, c2=2.0),
    ]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_axes(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    x_label: str,
    y_label: str,
    title: str,
) -> None:
    left, top, right, bottom = box
    dark = "#1F2937"
    draw.line((left, bottom, right, bottom), fill=dark, width=3)
    draw.line((left, top, left, bottom), fill=dark, width=3)
    draw.text(((left + right) / 2, bottom + 62), x_label, fill=dark, font=load_font(28), anchor="mm")
    draw.text((left, top - 24), y_label, fill=dark, font=load_font(26), anchor="ls")
    draw.text(((left + right) / 2, 45), title, fill="#111827", font=load_font(38, True), anchor="mm")


def save_convergence_chart(
    output_path: Path,
    histories: dict[str, np.ndarray],
    iterations: int,
    dimension: int,
) -> None:
    width, height = 1800, 1050
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    box = (190, 130, 1680, 870)
    draw_axes(draw, box, "Iteration", "log10(median best objective)", f"PSO convergence on {dimension}-D Ackley")
    left, top, right, bottom = box
    y_min, y_max = -15.0, 2.0
    for tick in range(-15, 3, 3):
        y = bottom - (tick - y_min) / (y_max - y_min) * (bottom - top)
        draw.line((left, y, right, y), fill="#E5E7EB", width=2)
        draw.text((left - 20, y), str(tick), fill="#374151", font=load_font(24), anchor="rm")
    for tick in range(0, iterations + 1, max(1, iterations // 5)):
        x = left + tick / iterations * (right - left)
        draw.line((x, bottom, x, bottom + 10), fill="#374151", width=2)
        draw.text((x, bottom + 18), str(tick), fill="#374151", font=load_font(24), anchor="ma")

    colors = ["#2563EB", "#DC2626", "#059669", "#7C3AED", "#D97706"]
    for (name, history), color in zip(histories.items(), colors):
        median_history = np.median(history, axis=0)
        y_values = np.log10(np.maximum(median_history, 1e-15))
        points = []
        for index, value in enumerate(y_values):
            x = left + index / iterations * (right - left)
            y = bottom - (float(value) - y_min) / (y_max - y_min) * (bottom - top)
            points.append((x, min(bottom, max(top, y))))
        draw.line(points, fill=color, width=5)

    legend_x, legend_y = 1260, 410
    draw.rounded_rectangle((legend_x - 25, legend_y - 28, 1635, legend_y + 190), radius=18, fill="white", outline="#D1D5DB", width=2)
    for index, (name, color) in enumerate(zip(histories, colors)):
        y = legend_y + index * 42
        draw.line((legend_x, y, legend_x + 55, y), fill=color, width=6)
        draw.text((legend_x + 70, y), name, fill="#111827", font=load_font(24), anchor="lm")
    image.save(output_path, quality=95)


def save_parameter_chart(output_path: Path, summaries: list[dict[str, float | str]]) -> None:
    width, height = 1800, 1050
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    box = (260, 130, 1680, 860)
    draw_axes(draw, box, "Configuration", "log10(median final objective)", "Parameter comparison")
    left, top, right, bottom = box
    values = [math.log10(max(float(row["median"]), 1e-15)) for row in summaries]
    y_min = min(-15.0, math.floor(min(values)))
    y_max = max(2.0, math.ceil(max(values)))
    for tick in range(int(y_min), int(y_max) + 1, 3):
        y = bottom - (tick - y_min) / (y_max - y_min) * (bottom - top)
        draw.line((left, y, right, y), fill="#E5E7EB", width=2)
        draw.text((left - 20, y), str(tick), fill="#374151", font=load_font(24), anchor="rm")
    step = (right - left) / len(summaries)
    bar_width = step * 0.62
    zero_y = bottom - (0.0 - y_min) / (y_max - y_min) * (bottom - top)
    for index, (row, value) in enumerate(zip(summaries, values)):
        x_center = left + (index + 0.5) * step
        y = bottom - (value - y_min) / (y_max - y_min) * (bottom - top)
        color = "#2563EB" if row["name"] == "B_baseline" else "#60A5FA"
        draw.rectangle((x_center - bar_width / 2, min(y, zero_y), x_center + bar_width / 2, max(y, zero_y)), fill=color)
        draw.text((x_center, bottom + 18), str(row["name"]), fill="#374151", font=load_font(21), anchor="ma")
        draw.text((x_center, y - 10), f"{float(row['median']):.1e}", fill="#111827", font=load_font(20), anchor="ms")
    image.save(output_path, quality=95)


def run_experiments(
    dimension: int,
    runs: int,
    iterations: int,
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    configs = experiment_configs(iterations)
    raw_rows: list[dict[str, float | int | str]] = []
    summaries: list[dict[str, float | str]] = []
    selected_histories: dict[str, np.ndarray] = {}

    for config_index, config in enumerate(configs):
        final_values = []
        run_histories = []
        best_positions = []
        for run_index in range(runs):
            seed = 20261109 + run_index
            value, position, history = particle_swarm_optimize(dimension, config, seed)
            final_values.append(value)
            run_histories.append(history)
            best_positions.append(position)
            raw_rows.append(
                {
                    "config": config.name,
                    "run": run_index + 1,
                    "seed": seed,
                    "particles": config.particles,
                    "iterations": config.iterations,
                    "w": config.inertia,
                    "c1": config.c1,
                    "c2": config.c2,
                    "final_value": value,
                    "distance_to_origin": float(np.linalg.norm(position)),
                }
            )
        values = np.asarray(final_values)
        summaries.append(
            {
                "name": config.name,
                "particles": config.particles,
                "iterations": config.iterations,
                "w": config.inertia,
                "c1": config.c1,
                "c2": config.c2,
                "best": float(np.min(values)),
                "mean": float(np.mean(values)),
                "median": float(np.median(values)),
                "std": float(np.std(values, ddof=1)),
                "success_rate": float(np.mean(values < 1e-6)),
            }
        )
        if config.name in {"B_baseline", "S80", "W04", "W09", "C05_20"}:
            selected_histories[config.name] = np.asarray(run_histories)
        print(f"[{config_index + 1}/{len(configs)}] {config.name}: median={np.median(values):.6e}")

    with (output_dir / "raw_results.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(raw_rows[0].keys()))
        writer.writeheader()
        writer.writerows(raw_rows)
    with (output_dir / "summary_results.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(summaries[0].keys()))
        writer.writeheader()
        writer.writerows(summaries)

    save_convergence_chart(output_dir / "convergence_comparison.png", selected_histories, iterations, dimension)
    save_parameter_chart(output_dir / "parameter_comparison.png", summaries)

    best_summary = min(summaries, key=lambda row: float(row["median"]))
    print("\n实验完成")
    print(f"维数: {dimension}; 每组独立运行: {runs}; 迭代次数: {iterations}")
    print(f"中位数最优参数组: {best_summary['name']}, median={float(best_summary['median']):.6e}")
    print(f"结果目录: {output_dir.resolve()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PSO 求解 Ackley 函数并执行参数实验")
    parser.add_argument("--dimension", type=int, default=20, help="Ackley 函数维数，默认 20")
    parser.add_argument("--runs", type=int, default=20, help="每组参数独立运行次数，默认 20")
    parser.add_argument("--iterations", type=int, default=500, help="最大迭代次数，默认 500")
    parser.add_argument("--output", type=Path, default=Path("实验结果"), help="结果输出目录")
    return parser.parse_args()


if __name__ == "__main__":
    arguments = parse_args()
    run_experiments(arguments.dimension, arguments.runs, arguments.iterations, arguments.output)
