import os, sys, time, json
import numpy as np
import torch, timm, faiss
from PIL import Image
from sklearn.metrics import f1_score
from app.database import SessionLocal
from app.models import ReferenceImage

split = sys.argv[1] if len(sys.argv) > 1 else "valid"
ROOT = os.path.expanduser("~/Documents/FYP/car parts")

model = timm.create_model("efficientnet_b2", pretrained=True, num_classes=0)
model.eval()
cfg = timm.data.resolve_data_config({}, model=model)
transform = timm.data.create_transform(**cfg)

index = faiss.read_index("data/parts.index")
db = SessionLocal()
rows = db.query(ReferenceImage).order_by(ReferenceImage.embedding_index).all()
ref_labels = [r.file_path.split("/")[1] for r in rows]  # folder name of each reference image

split_dir = os.path.join(ROOT, split)
items = []
for folder in sorted(os.listdir(split_dir)):
    fdir = os.path.join(split_dir, folder)
    if os.path.isdir(fdir):
        for f in sorted(os.listdir(fdir)):
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                items.append((os.path.join(fdir, f), folder))
print(f"Evaluating on '{split}': {len(items)} images")

y_true, top1, top5 = [], [], []
start = time.time()
with torch.no_grad():
    for path, label in items:
        img = transform(Image.open(path).convert("RGB")).unsqueeze(0)
        q = model(img).numpy().astype("float32")
        faiss.normalize_L2(q)
        scores, ids = index.search(q, index.ntotal)  # 50 closest reference images
        best = {}
        for s, i in zip(scores[0], ids[0]):
            lab = ref_labels[i]
            if lab not in best:
                best[lab] = s  # first hit is that part's highest score
        ranked = sorted(best, key=best.get, reverse=True)
        y_true.append(label)
        top1.append(ranked[0])
        top5.append(ranked[:5])

elapsed = time.time() - start
acc1 = float(np.mean([p == t for p, t in zip(top1, y_true)]))
acc5 = float(np.mean([t in p for p, t in zip(top5, y_true)]))
f1 = float(f1_score(y_true, top1, average="macro"))
avg_ms = elapsed / len(items) * 1000

print(f"Top-1 accuracy: {acc1*100:.1f}%")
print(f"Top-5 accuracy: {acc5*100:.1f}%")
print(f"Macro F1:       {f1:.3f}")
print(f"Avg time per image: {avg_ms:.0f} ms")

wrong = {}
for t, p in zip(y_true, top1):
    if t != p:
        wrong[(t, p)] = wrong.get((t, p), 0) + 1
print("Most common mistakes (true -> predicted):")
for (t, p), n in sorted(wrong.items(), key=lambda x: -x[1])[:5]:
    print(f"  {t} -> {p}: {n}")

json.dump({"split": split, "images": len(items), "top1": acc1, "top5": acc5,
           "macro_f1": f1, "avg_ms": avg_ms}, open(f"baseline_{split}.json", "w"), indent=2)
print(f"Saved baseline_{split}.json")
