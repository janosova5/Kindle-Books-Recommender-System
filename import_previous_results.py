"""One-off: writes the results of the previous notebook run to artifacts/results/,
so that the notebook does not have to retrain (values taken from the printed outputs; some rounded to 4 decimals).
Run from the notebooks folder:  %run ../import_previous_results.py
"""
import json
from pathlib import Path

RES = Path(__file__).resolve().parent / "artifacts" / "results"
RES.mkdir(parents=True, exist_ok=True)

def save(name, obj):
    (RES / f"{name}.json").write_text(json.dumps(obj, indent=2))

save("popularity", {"recall": 0.0145, "ndcg": 0.0081, "params": {"window_days": 91}})

knn = [(50, 0, 0.0594, 0.0368), (50, 10, 0.0596, 0.0363), (50, 50, 0.0560, 0.0343),
       (100, 0, 0.06009741470537597, 0.03683953182882026), (100, 10, 0.0589, 0.0358), (100, 50, 0.0561, 0.0341),
       (200, 0, 0.0598, 0.0367), (200, 10, 0.0583, 0.0357), (200, 50, 0.0559, 0.0340),
       (400, 0, 0.0597, 0.0367), (400, 10, 0.0591, 0.0360), (400, 50, 0.0559, 0.0342)]
save("itemknn", {"grid": [{"k": k, "shrink": s, "recall": r, "ndcg": n} for k, s, r, n in knn],
                 "recall": 0.06009741470537597, "ndcg": 0.03683953182882026, "params": {"k": 100, "shrink": 0}})

ease = [(30, 0.0604, 0.0364, 1.3e-04, 1488), (300, 0.056872642159964765, 0.0339017555974056, 7.784366607666016e-05, 1482),
        (1000, 0.0518, 0.0312, 1.2e-02, 88), (3000, 0.0470, 0.0287, 1.5e-03, 93)]
save("ease", {"grid": [{"lambda": l, "recall": r, "ndcg": n, "residual": e, "seconds": t} for l, r, n, e, t in ease],
              "recall": 0.0604, "ndcg": 0.0364, "params": {"lambda": 30, "n_items": 30000},
              "check": {"max_abs_residual_GP_minus_I": 1.3e-04}})

als = [(32, 0.01, 5, 0.0148, 0.0088), (32, 0.01, 20, 0.0169, 0.0097), (32, 0.1, 5, 0.0148, 0.0087),
       (32, 0.1, 20, 0.0169, 0.0097), (32, 1.0, 5, 0.0148, 0.0087), (32, 1.0, 20, 0.0171, 0.0098),
       (64, 0.01, 5, 0.0184, 0.0108), (64, 0.01, 20, 0.0225, 0.0127), (64, 0.1, 5, 0.0187, 0.0109),
       (64, 0.1, 20, 0.0225, 0.0128), (64, 1.0, 5, 0.0189, 0.0109), (64, 1.0, 20, 0.0229, 0.0129),
       (128, 0.01, 5, 0.0237, 0.0138), (128, 0.01, 20, 0.029103245414579714, 0.01701476037736711),
       (128, 0.1, 5, 0.0236, 0.0137), (128, 0.1, 20, 0.0289, 0.0170), (128, 1.0, 5, 0.0235, 0.0136),
       (128, 1.0, 20, 0.0290, 0.0170), (128, 1.0, 50, 0.0323, 0.0190), (128, 1.0, 100, 0.0349, 0.0204),
       (128, 10.0, 20, 0.0289, 0.0167), (128, 10.0, 50, 0.0324, 0.0191), (128, 10.0, 100, 0.0349, 0.0203),
       (256, 1.0, 20, 0.0376, 0.0225), (256, 1.0, 50, 0.0420, 0.0250),
       (256, 1.0, 100, 0.04637509852578195, 0.027299067372008143), (256, 10.0, 20, 0.0369, 0.0221),
       (256, 10.0, 50, 0.0413, 0.0246), (256, 10.0, 100, 0.0451, 0.0264), (256, 1.0, 200, 0.0497, 0.0294),
       (256, 1.0, 400, 0.0523, 0.0309), (512, 1.0, 100, 0.0576, 0.0338),
       (512, 1.0, 200, 0.05924649896460861, 0.03550006368672071), (512, 1.0, 400, 0.0583, 0.0353),
       (1024, 1.0, 200, 0.0641350804361811, 0.03942855799075483)]
save("als", {"grid": [{"factors": f, "regularization": g, "alpha": a, "recall": r, "ndcg": n} for f, g, a, r, n in als],
             "recall": 0.0641350804361811, "ndcg": 0.03942855799075483,
             "params": {"factors": 1024, "regularization": 1.0, "alpha": 200, "iterations": 15},
             "check": {"final_loss_30it": 0.0014125342678284714, "loss_rel_change_last5": 0.0574,
                       "recall_seeds_mean": 0.06458492726830962, "recall_seeds_sd": 0.0010712470404214529}})

bpr = [(0.01, 0.0169, 0.0103), (0.05, 0.03222724774607059, 0.01805593665521127),
       (0.1, 0.0364, 0.0205), (0.2, 0.03901849386163541, 0.022377745145656998)]
save("bpr", {"grid": [{"learning_rate": lr, "recall": r, "ndcg": n} for lr, r, n in bpr],
             "recall": 0.03901849386163541, "ndcg": 0.022377745145656998,
             "params": {"factors": 1024, "learning_rate": 0.2, "regularization": 0.01, "iterations": 100},
             "check": {"recall_seeds_mean": 0.03766183328021381, "recall_seeds_sd": 0.0007961483662831166},
             "vs_ALS": {"top10_overlap": 0.2038, "median_pop_rank_ALS": 3191.0, "median_pop_rank_BPR": 3702.0}})

save("stability", {"Popularity": 0.0153, "ItemKNN": 0.0608, "ALS": 0.0650, "BPR": 0.0357})

save("export", {"foldin_matches_implicit": [True, True], "top10_overlap_float32_vs_float16": 1.0,
                "file_sizes_MB": {"catalog.parquet": 1.7, "itemknn_sim.npz": 14.0, "als_item_factors.npy": 61.4,
                                  "popularity.json": 0.0, "model_params.json": 0.0}})
print("Written to", RES)
