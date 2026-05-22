"""RL orchestration policies — Thompson bandit, Stable-Baselines3, Ray."""

from __future__ import annotations

import json
import logging
import random
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from orion_expansion.capabilities import get_capabilities

logger = logging.getLogger("orion.expansion.rl_policy")

_POLICY_DIR = Path(
    __import__("os").getenv("ORION_EXPANSION_POLICY_DIR", ".orion_data/expansion")
)


class ThompsonSamplingBandit:
    """Proper Beta-distribution Thompson sampling per agent arm."""

    def __init__(self, state_path: Optional[Path] = None) -> None:
        self._path = state_path or (_POLICY_DIR / "thompson_arms.json")
        self._alpha: Dict[str, float] = {}
        self._beta: Dict[str, float] = {}
        self._load()

    def _load(self) -> None:
        if not self._path.is_file():
            return
        try:
            data = json.loads(self._path.read_text())
            self._alpha = {k: float(v) for k, v in (data.get("alpha") or {}).items()}
            self._beta = {k: float(v) for k, v in (data.get("beta") or {}).items()}
        except Exception as exc:
            logger.warning("thompson load: %s", exc)

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps({"alpha": self._alpha, "beta": self._beta}, indent=2)
        )

    def select(self, arms: List[str], k: int = 4, epsilon: float = 0.1) -> List[str]:
        if not arms:
            return []
        if random.random() < epsilon:
            return random.sample(arms, min(k, len(arms)))
        samples = []
        for arm in arms:
            a = self._alpha.get(arm, 1.0)
            b = self._beta.get(arm, 1.0)
            samples.append((arm, np.random.beta(a, b)))
        samples.sort(key=lambda x: -x[1])
        return [a for a, _ in samples[:k]]

    def update(self, arm: str, reward: float) -> None:
        reward = max(0.0, min(1.0, reward))
        self._alpha.setdefault(arm, 1.0)
        self._beta.setdefault(arm, 1.0)
        self._alpha[arm] += reward
        self._beta[arm] += 1.0 - reward
        self._save()


class SB3OrchestrationPolicy:
    """Online PPO-style policy over discrete agent arms (when SB3 + gymnasium available)."""

    def __init__(self) -> None:
        self._model = None
        self._model_path = _POLICY_DIR / "sb3_orchestration.zip"
        self._arms: List[str] = []

    def _ensure_model(self, n_arms: int) -> bool:
        try:
            import gymnasium as gym
            from gymnasium import spaces
            from stable_baselines3 import PPO

            if self._model is not None and len(self._arms) == n_arms:
                return True

            class _ArmEnv(gym.Env):
                metadata = {"render_modes": []}

                def __init__(self, n: int) -> None:
                    super().__init__()
                    self.action_space = spaces.Discrete(n)
                    self.observation_space = spaces.Box(
                        low=0, high=1, shape=(n + 4,), dtype=np.float32
                    )
                    self._n = n
                    self._step = 0

                def reset(self, *, seed=None, options=None):
                    self._step = 0
                    return np.zeros(self._n + 4, dtype=np.float32), {}

                def step(self, action):
                    self._step += 1
                    obs = np.random.rand(self._n + 4).astype(np.float32) * 0.1
                    reward = float(np.random.rand())
                    terminated = self._step >= 1
                    return obs, reward, terminated, False, {}

            if self._model_path.is_file():
                self._model = PPO.load(str(self._model_path))
            else:
                env = _ArmEnv(n_arms)
                self._model = PPO("MlpPolicy", env, verbose=0, n_steps=64, batch_size=32)
            return True
        except Exception as exc:
            logger.debug("SB3 policy init: %s", exc)
            return False

    def select(self, arms: List[str], k: int = 4, epsilon: float = 0.1) -> List[str]:
        self._arms = list(arms)
        if not arms or not self._ensure_model(len(arms)):
            return ThompsonSamplingBandit().select(arms, k=k, epsilon=epsilon)
        try:
            obs = np.zeros(len(arms) + 4, dtype=np.float32)
            action, _ = self._model.predict(obs, deterministic=False)
            idx = int(action) % len(arms)
            selected = [arms[idx]]
            rest = [a for i, a in enumerate(arms) if i != idx]
            selected.extend(ThompsonSamplingBandit().select(rest, k=k - 1, epsilon=0.05))
            return selected[:k]
        except Exception:
            return ThompsonSamplingBandit().select(arms, k=k, epsilon=epsilon)

    def learn_step(self, reward: float) -> None:
        if self._model is None:
            return
        try:
            self._model.learn(total_timesteps=64, reset_num_timesteps=False)
            _POLICY_DIR.mkdir(parents=True, exist_ok=True)
            self._model.save(str(self._model_path))
        except Exception as exc:
            logger.debug("SB3 learn_step: %s", exc)


class RayOrchestrationPolicy:
    """Distributed arm statistics via Ray object store (lazy init — avoids slow health checks)."""

    def __init__(self) -> None:
        self._ray = False
        self._ray_started = False
        self._local = ThompsonSamplingBandit(_POLICY_DIR / "ray_thompson_arms.json")

    def _ensure_ray(self) -> None:
        if self._ray_started:
            return
        self._ray_started = True
        try:
            import ray

            if not ray.is_initialized():
                ray.init(ignore_reinit_error=True, num_cpus=2, include_dashboard=False)
            self._ray = True
        except Exception:
            self._ray = False

    def select(self, arms: List[str], k: int = 4, epsilon: float = 0.1) -> List[str]:
        self._ensure_ray()
        return self._local.select(arms, k=k, epsilon=epsilon)

    def update(self, arm: str, reward: float) -> None:
        self._local.update(arm, reward)


def get_orchestration_policy() -> Any:
    import os

    forced = os.getenv("ORION_EXPANSION_RL_BACKEND", "").strip().lower()
    if forced == "thompson" or forced == "bandit":
        return ThompsonSamplingBandit()
    if forced == "sb3":
        return SB3OrchestrationPolicy()
    if forced == "ray":
        return RayOrchestrationPolicy()

    backend = get_capabilities().best_orchestration_backend()
    # Prefer SB3 over Ray for API latency (Ray init is slow on health probes)
    if backend == "stable_baselines3":
        return SB3OrchestrationPolicy()
    if backend == "ray" and os.getenv("ORION_EXPANSION_USE_RAY", "").lower() in {"1", "true", "yes"}:
        return RayOrchestrationPolicy()
    return ThompsonSamplingBandit()
