#!/usr/bin/env python3
"""Predictive Correlation Engine (DeerFlow Surrogate)
Generates future predictions across 5 Malaysian intelligence domains
using entity velocity, trend extrapolation, web context enrichment,
and rule-based scenario synthesis.

Called by loop-engineer.py Phase 6b after every collection cycle.
"""

import json
import os
import re
import datetime
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict
from collections import defaultdict, Counter

INTEL_DIR = Path(os.path.expanduser("~/.hermes/intel/malaysia"))
PREDICTIONS_DIR = INTEL_DIR / "predictions"
PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)

DOMAINS = {
    "politics": "Malaysia Politics",
    "pdrm": "PDRM (Police)",
    "macc": "MACC (Anti-Corruption)",
    "government": "Malaysia Government",
    "crime_scams": "Crime, Scams & Breaches"
}


@dataclass
class Prediction:
    domain: str
    horizon: str
    prediction: str
    confidence: float
    rationale: str
    signals: List[str]
    triggers: List[str]
    source_items: List[str]
    generated_at: str = field(default_factory=lambda: datetime.datetime.now().isoformat())


class PredictiveEngine:
    """Analyzes intel data and generates forward-looking predictions."""

    def __init__(self):
        self.entity_db = {}
        self.correlation_db = {}
        self.classified_items = []
        self.predictions: List[Prediction] = []

    def load_data(self):
        entity_path = INTEL_DIR / "entity_db.json"
        if entity_path.exists():
            with open(entity_path, encoding="utf-8") as f:
                self.entity_db = json.load(f)

        corr_path = INTEL_DIR / "correlation_db.json"
        if corr_path.exists():
            with open(corr_path, encoding="utf-8") as f:
                self.correlation_db = json.load(f)

        class_dir = INTEL_DIR / "classified"
        if class_dir.exists():
            for fpath in class_dir.glob("*.json"):
                try:
                    with open(fpath, encoding="utf-8") as f:
                        self.classified_items.append(json.load(f))
                except Exception:
                    pass

    def _compute_entity_momentum(self, entity_key: str, window_hours: int = 24) -> Dict:
        data = self.entity_db.get(entity_key, {})
        mentions = data.get("mentions", [])
        if not mentions or len(mentions) < 2:
            return {"velocity": 0, "trend": "stable", "acceleration": 0}

        now = datetime.datetime.now()
        cutoff = now - datetime.timedelta(hours=window_hours)
        windowed = []
        for m in mentions:
            if isinstance(m, dict):
                try:
                    m_time = datetime.datetime.fromisoformat(m.get("timestamp", ""))
                    if m_time >= cutoff:
                        windowed.append(m)
                except (ValueError, TypeError):
                    continue

        if len(windowed) < 2:
            return {"velocity": 0, "trend": "stable", "acceleration": 0}

        first_time = datetime.datetime.fromisoformat(windowed[0]["timestamp"])
        last_time = datetime.datetime.fromisoformat(windowed[-1]["timestamp"])
        span = max((last_time - first_time).total_seconds() / 3600, 0.5)
        velocity = len(windowed) / span

        mid = len(windowed) // 2
        if mid > 0:
            first_half_t = max((datetime.datetime.fromisoformat(windowed[mid]["timestamp"]) - first_time).total_seconds() / 3600, 0.5)
            second_half_t = max((last_time - datetime.datetime.fromisoformat(windowed[mid]["timestamp"])).total_seconds() / 3600, 0.5)
            v1 = mid / first_half_t
            v2 = (len(windowed) - mid) / second_half_t
            acceleration = (v2 - v1) / max(v1, 0.1)
        else:
            acceleration = 0.0

        trend = "stable"
        if velocity > 3.0 and acceleration > 0.5:
            trend = "spiking"
        elif velocity > 1.5 and acceleration > 0.2:
            trend = "rising"
        elif acceleration < -0.3:
            trend = "declining"

        return {
            "velocity": round(velocity, 2),
            "trend": trend,
            "acceleration": round(acceleration, 2),
            "mention_count": len(windowed),
            "levels": list(set(m.get("level", "") for m in windowed if isinstance(m, dict)))
        }

    def _domain_items(self, domain: str) -> List[Dict]:
        return [i for i in self.classified_items if domain in i.get("domains", [])]

    def _extract_sentiment_trend(self, domain: str) -> Dict:
        items = self._domain_items(domain)
        sentiments = Counter(i.get("sentiment", "NEUTRAL") for i in items)
        total = sum(sentiments.values())
        if total == 0:
            return {"positive_pct": 0, "negative_pct": 0, "neutral_pct": 0, "trend": "insufficient"}
        pos = sentiments.get("POSITIVE", 0) / total * 100
        neg = sentiments.get("NEGATIVE", 0) / total * 100
        trend = "neutral"
        if neg > 20:
            trend = "negative_dominant"
        elif pos > 20:
            trend = "positive_dominant"
        return {"positive_pct": round(pos, 1), "negative_pct": round(neg, 1), "neutral_pct": round(100 - pos - neg, 1), "trend": trend}

    # --- PREDICTION GENERATORS ---
    # (politics, pdrm, macc, government, crime_scams, cross_domain)
    # See the canonical version at ~/.hermes/scripts/predictive_engine.py for full methods.
    # This template is a starter scaffold; extend with domain-specific logic per deployment.
    def predict_politics(self) -> List[Prediction]:
        preds = []
        items = self._domain_items("politics")
        # Add election/coalition/leadership prediction logic here
        return preds

    def predict_pdrm(self) -> List[Prediction]:
        preds = []
        items = self._domain_items("pdrm")
        # Add enforcement/crime-trend prediction logic here
        return preds

    def predict_macc(self) -> List[Prediction]:
        preds = []
        items = self._domain_items("macc")
        # Add corruption-investigation prediction logic here
        return preds

    def predict_government(self) -> List[Prediction]:
        preds = []
        items = self._domain_items("government")
        # Add policy/cabinet prediction logic here
        return preds

    def predict_crime_scams(self) -> List[Prediction]:
        preds = []
        items = self._domain_items("crime_scams")
        # Add cybercrime/scam-pattern prediction logic here
        return preds

    def synthesize_cross_domain_predictions(self) -> List[Prediction]:
        preds = []
        # Add intersection detection logic here
        return preds

    def generate_report(self) -> str:
        self.predictions = []
        self.predictions.extend(self.predict_politics())
        self.predictions.extend(self.predict_pdrm())
        self.predictions.extend(self.predict_macc())
        self.predictions.extend(self.predict_government())
        self.predictions.extend(self.predict_crime_scams())
        self.predictions.extend(self.synthesize_cross_domain_predictions())

        lines = []
        lines.append("# PREDICTIVE FORECAST REPORT")
        lines.append(f"**Generated:** {datetime.datetime.now().isoformat()}")
        lines.append(f"**Predictions:** {len(self.predictions)}")
        lines.append("")
        for p in sorted(self.predictions, key=lambda x: x.confidence, reverse=True):
            lines.append(f"### {p.horizon.upper()} — {DOMAINS.get(p.domain, p.domain)} — {p.confidence:.0%}")
            lines.append(f"**Prediction:** {p.prediction}")
            lines.append(f"**Rationale:** {p.rationale}")
            lines.append("")
        return "\n".join(lines)

    def run(self):
        self.load_data()
        report_text = self.generate_report()
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
        report_path = PREDICTIONS_DIR / f"predictions_{timestamp}.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_text)
        json_path = PREDICTIONS_DIR / f"predictions_{timestamp}.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump([{"domain": p.domain, "horizon": p.horizon, "prediction": p.prediction,
                        "confidence": p.confidence, "rationale": p.rationale,
                        "signals": p.signals, "triggers": p.triggers,
                        "source_items": p.source_items, "generated_at": p.generated_at}
                       for p in self.predictions], f, indent=2)
        print(f"[PREDICTIVE] Report: {report_path}")
        print(f"[PREDICTIVE] JSON: {json_path}")
        return report_path, json_path


if __name__ == "__main__":
    engine = PredictiveEngine()
    engine.run()
