import os, json

ROOT = os.path.expanduser("~/Documents/FYP/car parts")
EXT = (".jpg", ".jpeg", ".png", ".webp")

report = {}
for split in ["train", "valid", "test"]:
    path = os.path.join(ROOT, split)
    classes = sorted(d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d)))
    counts = {}
    for c in classes:
        files = os.listdir(os.path.join(path, c))
        counts[c] = sum(1 for f in files if f.lower().endswith(EXT))
    report[split] = counts
    print(split, "-> classes:", len(classes), " images:", sum(counts.values()))

same = report["train"].keys() == report["valid"].keys() == report["test"].keys()
print("Same classes in all splits:", same)

with open("dataset_report.json", "w") as f:
    json.dump(report, f, indent=2)
print("Saved dataset_report.json")
