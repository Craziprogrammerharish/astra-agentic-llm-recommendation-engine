"""Evaluate human-labelled JSONL predictions; no API calls or invented labels."""
import argparse,json,statistics
from evaluation import ranking_metrics
p=argparse.ArgumentParser();p.add_argument('dataset');p.add_argument('--mlflow',action='store_true');p.add_argument('--k',type=int,default=5);a=p.parse_args()
if a.k<1:p.error('k must be positive')
with open(a.dataset) as f: rows=[json.loads(line) for line in f if line.strip()]
if not rows:p.error('dataset is empty')
metrics=[ranking_metrics(r['predicted'],r['relevant'],a.k) for r in rows]; result={k:statistics.mean(v) for k in metrics[0] if (v:=[m[k] for m in metrics if m[k] is not None])};print(json.dumps(result,indent=2))
if a.mlflow:
    import mlflow
    mlflow.set_experiment('astra-ranking-evaluation')
    with mlflow.start_run():
        mlflow.log_params({'k':a.k,'cases':len(rows)});mlflow.log_metrics(result)
