"""SaaS-grade aggregate scoring report."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class SaaSGradeReport:
    status: str = "ok"  # ok | degraded | blocked
    dimensions: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    strong_tiers: List[str] = field(default_factory=list)
    weak_tiers: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "dimensions": self.dimensions,
            "strong_tiers": self.strong_tiers,
            "weak_tiers": self.weak_tiers,
            "recommendations": self.recommendations,
            "summary": (
                "ORION SaaS-grade ontology-native validator-first scientific intelligence"
                if self.status == "ok"
                else f"SaaS governance {self.status}"
            ),
        }

    def record(self, name: str, score: float, target: float, passed: bool, detail: str = "") -> None:
        tier = "STRONG" if passed and score >= target * 0.95 else ("MODERATE" if passed else "WEAK")
        self.dimensions[name] = {
            "score": round(score, 4),
            "target": target,
            "passed": passed,
            "tier": tier,
            "detail": detail,
        }
        if tier == "STRONG":
            self.strong_tiers.append(name)
        elif tier == "WEAK":
            self.weak_tiers.append(name)
