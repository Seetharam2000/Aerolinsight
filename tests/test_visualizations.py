import shutil
from pathlib import Path
import pandas as pd

from cancellation_system import CancellationVisualizer


def make_sample_df(n=200):
    import numpy as np
    rng = np.random.default_rng(42)
    origins = ['ATL', 'JFK', 'LAX', 'ORD']
    dests = ['JFK', 'LAX', 'ORD', 'ATL']
    data = {
        'origin': [rng.choice(origins) for _ in range(n)],
        'dest':   [rng.choice(dests) for _ in range(n)],
        'cancelled': rng.binomial(1, 0.12, n),
        'weather_delay': rng.exponential(15, n),
        'month': rng.integers(1, 13, n)
    }
    return pd.DataFrame(data)


def test_generate_visualizations_creates_files(tmp_path):
    # Use a clean outputs directory under tmp_path to avoid touching workspace files
    outputs = tmp_path / 'outputs'
    if outputs.exists():
        shutil.rmtree(outputs)

    df = make_sample_df(300)
    viz = CancellationVisualizer(df)

    # Temporarily chdir so outputs are created in tmp_path
    cwd = Path.cwd()
    try:
        Path.cwd().joinpath('dummy').mkdir(exist_ok=True)
        # change working directory to tmp_path
        import os
        os.chdir(tmp_path)
        viz.generate_all_visualizations()

        expected = [
            tmp_path / 'outputs' / 'route_network.png',
            tmp_path / 'outputs' / 'seasonal_patterns.png',
            tmp_path / 'outputs' / 'weather_impact.png',
        ]

        for p in expected:
            assert p.exists(), f"Expected output file {p} to exist"

    finally:
        os.chdir(cwd)
