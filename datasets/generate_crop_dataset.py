"""
Generates a documented 22-crop agricultural benchmark dataset (`crop_recommendation_dataset.csv`)
for training and evaluating the AgriSmart AI Scikit-learn crop recommendation engine.
"""
import csv
from pathlib import Path
import numpy as np

SEED = 42
SAMPLES_PER_CROP = 100

# Agro-climatic feature envelopes: (N_range, P_range, K_range, temp_range, hum_range, ph_range, rain_range)
CROP_PROFILES = {
    "rice": ((60, 99), (35, 60), (35, 45), (20.0, 27.0), (80.0, 85.0), (5.0, 7.8), (182.0, 298.0)),
    "maize": ((60, 100), (35, 60), (15, 25), (18.0, 26.5), (55.0, 74.0), (5.5, 7.0), (60.0, 110.0)),
    "chickpea": ((20, 60), (55, 80), (75, 85), (17.0, 21.0), (14.0, 20.0), (6.0, 8.8), (65.0, 95.0)),
    "kidneybeans": ((0, 40), (55, 80), (15, 25), (15.0, 24.5), (18.0, 25.0), (5.5, 6.0), (60.0, 150.0)),
    "pigeonpeas": ((0, 40), (55, 80), (15, 25), (18.0, 37.0), (30.0, 70.0), (4.5, 7.4), (90.0, 198.0)),
    "mothbeans": ((0, 40), (35, 60), (15, 25), (24.0, 32.0), (40.0, 65.0), (3.5, 9.9), (30.0, 75.0)),
    "mungbean": ((0, 40), (35, 60), (15, 25), (27.0, 30.0), (80.0, 90.0), (6.2, 7.2), (36.0, 60.0)),
    "blackgram": ((20, 60), (55, 80), (15, 25), (25.0, 35.0), (60.0, 70.0), (6.5, 7.8), (60.0, 75.0)),
    "lentil": ((0, 40), (55, 80), (15, 25), (18.0, 29.8), (60.0, 70.0), (5.9, 7.8), (35.0, 55.0)),
    "pomegranate": ((0, 40), (5, 30), (35, 45), (18.0, 25.0), (85.0, 95.0), (5.5, 7.2), (102.0, 112.0)),
    "banana": ((80, 120), (70, 95), (45, 55), (25.0, 30.0), (75.0, 85.0), (5.5, 6.5), (90.0, 120.0)),
    "mango": ((0, 40), (15, 40), (25, 35), (27.0, 36.0), (45.0, 55.0), (4.5, 7.0), (89.0, 101.0)),
    "grapes": ((0, 40), (120, 145), (195, 205), (9.0, 41.0), (80.0, 84.0), (5.5, 6.5), (65.0, 75.0)),
    "watermelon": ((80, 120), (5, 30), (45, 55), (24.0, 27.0), (80.0, 90.0), (6.0, 7.0), (40.0, 60.0)),
    "muskmelon": ((80, 120), (5, 30), (45, 55), (27.0, 30.0), (90.0, 95.0), (6.0, 6.8), (20.0, 30.0)),
    "apple": ((0, 40), (120, 145), (195, 205), (21.0, 24.0), (90.0, 95.0), (5.5, 6.5), (100.0, 125.0)),
    "orange": ((0, 40), (5, 30), (5, 15), (10.0, 34.0), (90.0, 95.0), (6.0, 8.0), (100.0, 120.0)),
    "papaya": ((30, 70), (45, 70), (45, 55), (23.0, 44.0), (90.0, 95.0), (6.5, 7.0), (40.0, 248.0)),
    "coconut": ((0, 40), (5, 30), (25, 35), (25.0, 30.0), (90.0, 100.0), (5.5, 6.5), (130.0, 225.0)),
    "cotton": ((100, 140), (35, 60), (15, 25), (22.0, 26.0), (75.0, 85.0), (5.8, 8.0), (60.0, 100.0)),
    "jute": ((60, 100), (35, 60), (35, 45), (23.0, 27.0), (70.0, 90.0), (6.0, 7.5), (150.0, 200.0)),
    "coffee": ((80, 120), (15, 40), (25, 35), (23.0, 28.0), (50.0, 70.0), (6.0, 7.5), (115.0, 199.0)),
}


def generate_dataset(output_path: Path | None = None) -> Path:
    rng = np.random.default_rng(SEED)
    target = output_path or (Path(__file__).resolve().parent / "crop_recommendation_dataset.csv")

    with target.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"])

        for crop, ranges in CROP_PROFILES.items():
            n_r, p_r, k_r, t_r, h_r, ph_r, r_r = ranges
            for _ in range(SAMPLES_PER_CROP):
                writer.writerow([
                    int(rng.integers(n_r[0], n_r[1] + 1)),
                    int(rng.integers(p_r[0], p_r[1] + 1)),
                    int(rng.integers(k_r[0], k_r[1] + 1)),
                    round(float(rng.uniform(t_r[0], t_r[1])), 2),
                    round(float(rng.uniform(h_r[0], h_r[1])), 2),
                    round(float(rng.uniform(ph_r[0], ph_r[1])), 2),
                    round(float(rng.uniform(r_r[0], r_r[1])), 2),
                    crop,
                ])
    return target


if __name__ == "__main__":
    out = generate_dataset()
    print(f"Generated documented crop recommendation dataset at: {out}")
