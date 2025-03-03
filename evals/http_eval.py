import httpx, json, argparse, time

def run(base="http://127.0.0.1:8000", n=3):
    cases = [
        {"q": "What is the refund policy?"},
        {"q": "How do I cancel my subscription?"},
        {"q": "What documents are supported?"},
    ]
    out = []
    with httpx.Client(timeout=30) as client:
        for c in cases[:n]:
            t0 = time.time()
            r = client.post(f"{base}/query/advanced", json={"question": c["q"]})
            dt = time.time() - t0
            body = {}
            try:
                body = r.json()
            except Exception:
                body = {"error": r.text[:200]}
            out.append({"question": c["q"], "status": r.status_code, "latency_ms": round(dt*1000,2), "body": body})
    print(json.dumps({"results": out}, indent=2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--n", type=int, default=3)
    args = ap.parse_args()
    run(args.base, args.n)
