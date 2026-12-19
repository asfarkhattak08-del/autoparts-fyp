import os, time
import numpy as np
import torch, timm, faiss
from PIL import Image
from torch.utils.data import Dataset, DataLoader
from app.database import SessionLocal
from app.models import ReferenceImage

ROOT = os.path.expanduser("~/Documents/FYP/car parts")
os.makedirs("data", exist_ok=True)

# Pretrained EfficientNet-B2 with its final classifier removed (num_classes=0),
# so it outputs an embedding instead of a class label.
model = timm.create_model("efficientnet_b2", pretrained=True, num_classes=0)
model.eval()
cfg = timm.data.resolve_data_config({}, model=model)
transform = timm.data.create_transform(**cfg)


class ImageSet(Dataset):
    def __init__(self, paths):
        self.paths = paths

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        img = Image.open(os.path.join(ROOT, self.paths[i])).convert("RGB")
        return transform(img)


db = SessionLocal()
rows = db.query(ReferenceImage).order_by(ReferenceImage.image_id).all()
paths = [r.file_path for r in rows]
print("Images to embed:", len(paths))

loader = DataLoader(ImageSet(paths), batch_size=32, num_workers=2)

feats = []
start = time.time()
with torch.no_grad():
    for b, batch in enumerate(loader):
        feats.append(model(batch).numpy())
        if b % 10 == 0:
            done = min((b + 1) * 32, len(paths))
            print(f"{done}/{len(paths)} done, {time.time() - start:.0f}s elapsed")

emb = np.vstack(feats).astype("float32")
faiss.normalize_L2(emb)  # so inner product = cosine similarity

index = faiss.IndexFlatIP(emb.shape[1])
index.add(emb)
faiss.write_index(index, "data/parts.index")
np.save("data/image_ids.npy", np.array([r.image_id for r in rows]))

for i, r in enumerate(rows):
    r.embedding_index = i
db.commit()

print("Embedding size:", emb.shape[1])
print("Saved data/parts.index with", index.ntotal, "vectors")
