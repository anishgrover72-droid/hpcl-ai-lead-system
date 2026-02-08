import numpy as np
from sklearn.preprocessing import OneHotEncoder

class FeatureBuilder:
    def __init__(self):
        self.encoder = OneHotEncoder(handle_unknown="ignore")
        self.fitted = False

    def fit(self, leads):
        X = [[l.industry, l.signal_type, l.source_type] for l in leads]
        self.encoder.fit(X)
        self.fitted = True

    def transform(self, leads):
        X_cat = [[l.industry, l.signal_type, l.source_type] for l in leads]
        X_cat = self.encoder.transform(X_cat).toarray()

        freshness = np.array([[max(0, 10 - l.days_since_signal)] for l in leads])

        return np.hstack([X_cat, freshness])