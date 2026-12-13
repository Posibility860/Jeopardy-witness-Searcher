import csv, os, re, sys
from pathlib import Path

DEFAULT = (r"jehovah'?s?'? witness|new world translation|watch ?tower bible|kingdom hall|"
           r"taze russell|russellites|torture stake|most accurate (bible|translation)|watchtower\.org")

term = os.environ.get("SEARCH_TERM", "").strip()
pattern = re.compile(re.escape(term) if term else DEFAULT, re.I)
data = Path(sys.argv[1])
csv.field_size_limit(10**9)

found = []
for name in ("combined_season1-42.tsv", "extra_matches.tsv"):
    files = [data / name] if (data / name).exists() else sorted(data.glob(name.split("_season")[0] + "*.tsv"))
    if not files:
        sys.exit(f"Missing {name} - the dataset layout may have changed")
    for path in files:
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if pattern.search(" ".join(v or "" for v in r.values())):
                    # In this dataset "answer" is the clue read aloud and "question" is the response.
                    found.append((r["air_date"], r["category"], r["answer"], r["question"]))

found.sort()
with open("results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["air_date", "category", "clue", "correct_response"])
    w.writerows(found)

print(f"{len(found)} matching clues\n")
for d, c, clue, resp in found:
    print(f"- **{d}** ({c}): {clue} *[{resp}]*")
