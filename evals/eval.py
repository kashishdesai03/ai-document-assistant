import json, argparse, random, os
from datetime import datetime

def main(n: int):
    path = os.path.join(os.path.dirname(__file__), "golden_set.jsonl")
    items = [json.loads(l) for l in open(path, encoding="utf-8")]
    sample = items[:n] if n <= len(items) else items
    results = []
    for it in sample:
        ref = it["reference_answer"].lower()
        required = [kw.lower() for kw in it.get("keywords", [])]
        score = sum(kw in ref for kw in required) / (len(required) or 1)
        results.append({"id": it["id"], "score": score})
    avg = sum(r["score"] for r in results) / (len(results) or 1)
    out = {"timestamp": datetime.utcnow().isoformat() + "Z","n": len(results),"avg_score": avg,"results": results}
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10)
    args = ap.parse_args()
    main(args.n)
