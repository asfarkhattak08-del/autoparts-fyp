import numpy as np
import torch, timm, faiss
from app.database import SessionLocal
from app.models import Part, ReferenceImage


class Matcher:
    def __init__(self):
        self.model = timm.create_model("efficientnet_b2", pretrained=True, num_classes=0)
        self.model.eval()
        cfg = timm.data.resolve_data_config({}, model=self.model)
        self.transform = timm.data.create_transform(**cfg)
        self.index = faiss.read_index("data/parts.index")

        db = SessionLocal()
        rows = db.query(ReferenceImage).order_by(ReferenceImage.embedding_index).all()
        self.ref_part_ids = [r.part_id for r in rows]
        self.parts = {
            p.part_id: {
                "part_id": p.part_id,
                "part_name": p.part_name,
                "part_number": p.part_number,
                "brand": p.brand,
                "category": p.category,
            }
            for p in db.query(Part).all()
        }
        db.close()

    def identify(self, images, k=5):
        with torch.no_grad():
            batch = torch.stack([self.transform(img) for img in images])
            feats = self.model(batch).numpy().astype("float32")
        q = feats.mean(axis=0, keepdims=True)  # average if several photos
        faiss.normalize_L2(q)
        scores, ids = self.index.search(q, self.index.ntotal)

        best = {}
        for s, i in zip(scores[0], ids[0]):
            pid = self.ref_part_ids[i]
            if pid not in best:
                best[pid] = float(s)

        ranked = sorted(best.items(), key=lambda x: -x[1])[:k]
        return [
            {"rank": n + 1, "score": round(s, 4), **self.parts[pid]}
            for n, (pid, s) in enumerate(ranked)
        ]
