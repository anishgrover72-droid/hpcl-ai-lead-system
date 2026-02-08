from sklearn.linear_model import LogisticRegression
import numpy as np
from typing import Optional

# Reason codes for explainability (Layer 5: Product-Need Inference)
REASON_CODES = {
    "tender_match": "Tender signal indicates procurement intent",
    "industry_energy": "Energy-intensive industry detected",
    "industry_infra": "Infrastructure sector; bitumen likely",
    "industry_chemical": "Chemical sector; solvents/hexane likely",
    "product_hint": "Explicit product mentioned in signal",
    "source_high": "High-credibility source (tender/news)",
    "weak_signal": "Inferred from weak signals; verify before acting",
}


class ProductClassifier:
    def __init__(self):
        self.model = LogisticRegression(max_iter=1000)
        self.trained = False

    def train(self, X, y):
        self.model.fit(X, y)
        self.trained = True

    def predict(self, X):
        """Single best prediction. Returns (product, confidence) or (None, None)."""
        top = self.predict_top_k(X, k=1)
        if not top:
            return None, None
        return top[0]["product"], top[0]["confidence"]

    def predict_top_k(self, X, k: int = 3) -> list[dict]:
        """
        Top-k product recommendations with confidence and reason codes.
        Returns [{"product": str, "confidence": float, "reason_code": str}, ...]
        """
        if not self.trained:
            return []

        probs = self.model.predict_proba(X)[0]
        classes = self.model.classes_
        order = np.argsort(probs)[::-1]

        results = []
        for i in range(min(k, len(order))):
            idx = order[i]
            product = classes[idx]
            conf = float(probs[idx])
            reason = self._infer_reason_code(product, X, idx) if X is not None else "weak_signal"
            results.append({
                "product": product,
                "confidence": round(conf, 2),
                "reason_code": reason,
            })
        return results

    def _infer_reason_code(self, product: str, X, idx: int) -> str:
        """Heuristic: pick reason based on product type."""
        p = str(product).lower()
        if "bitumen" in p:
            return "industry_infra"
        if "hsd" in p or "ldo" in p or "fo" in p:
            return "industry_energy"
        if "hexane" in p or "solvent" in p:
            return "industry_chemical"
        return "weak_signal"