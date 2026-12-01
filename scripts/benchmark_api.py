import argparse
import concurrent.futures
import json
import statistics
from pathlib import Path
from time import perf_counter
from urllib.error import HTTPError
from urllib.request import Request, urlopen

RECIPES = {
    "sederhana": ("Telur, bawang merah, garam, minyak", "Iris bawang. Kocok telur, bumbui, lalu dadar."),
    "bertahap": ("Tahu, santan, serai, bawang putih, cabai", "Haluskan bumbu. Tumis hingga wangi. Tambahkan santan dan tahu, aduk perlahan sampai meresap."),
    "lambat": ("Daging sapi, santan, lengkuas, serai, daun jeruk", "Ungkep daging dalam santan dan bumbu dengan api kecil selama dua jam. Aduk sesekali hingga bumbu menyusut."),
    "tanpa-durasi": ("Tempe, kencur, cabai, bawang, kemangi", "Panggang tempe. Ulek bumbu lalu masukkan tempe hangat dan kemangi. Aduk hingga bumbu melapisi tempe."),
    "durasi-eksplisit": ("Ayam, bawang putih, ketumbar, kunyit, daun salam", "Rebus ayam bersama bumbu selama 25 menit. Tiriskan, kemudian goreng selama 5 menit."),
    "teks-panjang": ("Singkong, kelapa parut, gula merah dan garam", "Kukus singkong. " + "Periksa tekstur dan aduk perlahan. " * 155 + "Sajikan dengan kelapa.")
}
MODELS = ["tfidf_lr", "bilstm", "indobert"]


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--base", default="http://127.0.0.1:8000")
    args.add_argument("--output", type=Path, required=True)
    config = args.parse_args()

    def analyze(pair):
        body = json.dumps(dict(ingredients=pair[0], instructions=pair[1], models=MODELS)).encode()
        start = perf_counter()
        request = Request(config.base + "/api/v1/predict", data=body, headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=120) as response:
                raw = response.read()
                return dict(http=response.status, elapsed_ms=(perf_counter() - start) * 1000,
                            bytes=len(raw), payload=json.loads(raw))
        except HTTPError as exc:
            return dict(http=exc.code, payload=json.loads(exc.read()))

    results = {label: analyze(recipe) for label, recipe in RECIPES.items()}
    repeated = [analyze(RECIPES["sederhana"]) for _ in range(5)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        concurrent_runs = list(executor.map(analyze, [RECIPES["bertahap"]] * 3))
    successful = [row for row in repeated if row["http"] == 200 and row["payload"]["status"] == "success"]
    output = {
        "smoke": results, "warm": repeated, "concurrency_http": sorted(row["http"] for row in concurrent_runs),
        "warm_median_ms": statistics.median(row["elapsed_ms"] for row in successful) if successful else None,
    }
    config.output.parent.mkdir(parents=True, exist_ok=True)
    config.output.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Successful repeated requests: {len(successful)}/5")
    print(f"Concurrent request statuses: {output['concurrency_http']}")
    if any(row["http"] != 200 or row["payload"]["status"] != "success" for row in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
