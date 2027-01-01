"""Deterministic planet generation, rarity, and contracts.

Luck to authorship: roll a seed, judge the planet, keep the favourites.
Standard library only.
"""
from __future__ import annotations

import hashlib
import math
import random
from dataclasses import asdict, dataclass, field

SIZES = [("dwarf", 0.30), ("terrestrial", 0.50), ("giant", 0.20)]
COMPOSITIONS = [("solid", 0.35), ("liquid", 0.25), ("mixed", 0.25), ("gas", 0.15)]
SUN_COLOURS = [
    ("white", 0.30, (245, 245, 235)),
    ("yellow", 0.30, (255, 214, 120)),
    ("orange", 0.18, (255, 160, 80)),
    ("red", 0.12, (255, 95, 85)),
    ("blue", 0.10, (130, 180, 255)),
]
ANOMALIES = [
    "monochrome", "glitching", "split", "hollow", "mirrored",
    "transparent-ocean", "crystalline", "patchwork",
]
ANOMALY_CHANCE = 0.005          # any anomaly: about 1 in 200 planets
LIFE_CHANCE = 0.004             # life: about 1 in 250 planets
RING_CHANCE_GIANT = 0.45
PALETTES = [
    ("violet-dusk", [(58, 36, 92), (112, 66, 150), (190, 120, 200), (240, 210, 235)]),
    ("deep-ocean", [(10, 42, 74), (16, 92, 140), (42, 160, 190), (190, 240, 235)]),
    ("ember", [(62, 24, 18), (140, 52, 28), (220, 110, 48), (255, 205, 140)]),
    ("moss", [(24, 52, 34), (52, 110, 62), (120, 180, 96), (225, 240, 190)]),
    ("rose-quartz", [(84, 36, 58), (160, 74, 104), (226, 140, 168), (252, 226, 232)]),
    ("glacier", [(30, 58, 86), (84, 138, 178), (164, 214, 235), (245, 252, 255)]),
    ("sandstorm", [(92, 64, 32), (168, 118, 58), (226, 178, 104), (252, 236, 196)]),
    ("void-teal", [(8, 34, 40), (14, 92, 96), (38, 168, 158), (190, 245, 225)]),
]
_NAME_A = ["Ara", "Vel", "Mor", "Syl", "Kae", "Nor", "Ilya", "Ren", "Tal", "Ond", "Mira", "Sol"]
_NAME_B = ["une", "aris", "ova", "eth", "ira", "on", "aya", "is", "une", "ora", "ek", "ia"]


def _rng(seed: str) -> random.Random:
    digest = hashlib.sha256(f"planet-seed-hunter:{seed}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _weighted(rng: random.Random, table):
    roll, acc = rng.random(), 0.0
    for item in table:
        acc += item[1]
        if roll < acc:
            return item
    return table[-1]


@dataclass
class Planet:
    seed: str
    name: str
    size: str
    composition: str
    sun_colour: str
    moons: int
    rings: bool
    life: bool
    anomaly: str | None
    palette: str
    rarity_one_in: int
    rarity_tier: str
    rarity_reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _tier(one_in: float) -> str:
    if one_in >= 2000:
        return "mythic"
    if one_in >= 450:
        return "legendary"
    if one_in >= 100:
        return "epic"
    if one_in >= 25:
        return "rare"
    if one_in >= 6:
        return "uncommon"
    return "common"


def generate(seed: str) -> Planet:
    """Generate the same planet for the same seed, every time."""
    seed = str(seed)
    rng = _rng(seed)
    size, size_p = _weighted(rng, SIZES)
    if size == "giant":
        composition, comp_p = ("gas", 0.85) if rng.random() < 0.85 else ("mixed", 0.15)
    else:
        composition, comp_p = _weighted(rng, [c for c in COMPOSITIONS if c[0] != "gas"])
        comp_p = comp_p / 0.85
    sun_colour, sun_p, _rgb = _weighted(rng, SUN_COLOURS)
    if size == "dwarf":
        moons, moon_p = 0, 1.0
    elif size == "terrestrial":
        moons = rng.choices([0, 1, 2, 3], weights=[25, 45, 22, 8])[0]
        moon_p = [0.25, 0.45, 0.22, 0.08][moons]
    else:
        moons = rng.choices([1, 2, 3, 4, 5, 6], weights=[15, 25, 25, 18, 11, 6])[0]
        moon_p = [0.15, 0.25, 0.25, 0.18, 0.11, 0.06][moons - 1]
    rings = size == "giant" and rng.random() < RING_CHANCE_GIANT
    ring_p = (RING_CHANCE_GIANT if rings else 1 - RING_CHANCE_GIANT) if size == "giant" else 1.0
    life = rng.random() < LIFE_CHANCE and composition in ("liquid", "mixed")
    life_p = LIFE_CHANCE if life else 1.0
    anomaly = rng.choice(ANOMALIES) if rng.random() < ANOMALY_CHANCE else None
    anomaly_p = ANOMALY_CHANCE / len(ANOMALIES) if anomaly else 1.0
    palette = rng.choice(PALETTES)[0]
    name = rng.choice(_NAME_A) + rng.choice(_NAME_B)

    # Rarity is time: score by how often the generator actually makes this.
    parts = [
        (size_p, f"{size} size"),
        (comp_p, f"{composition} composition"),
        (sun_p, f"{sun_colour} sun"),
        (moon_p, f"{moons} moon{'s' if moons != 1 else ''}"),
        (ring_p, "ringed giant" if rings else ""),
        (life_p, "life-bearing" if life else ""),
        (anomaly_p, f"{anomaly} anomaly" if anomaly else ""),
    ]
    probability = math.prod(p for p, _ in parts)
    one_in = max(1, round(1 / probability))
    reasons = [label for p, label in sorted(parts) if label and p < 0.50][:3]
    if life:
        reasons = ["life-bearing"] + [r for r in reasons if r != "life-bearing"]
    if anomaly:
        reasons = [f"{anomaly} anomaly"] + [r for r in reasons if "anomaly" not in r]
    return Planet(seed, name, size, composition, sun_colour, moons, rings,
                  life, anomaly, palette, one_in, _tier(one_in), reasons[:3])


CONTRACTS = [
    ("Ringed giant", lambda p: p.size == "giant" and p.rings),
    ("Ocean world", lambda p: p.composition == "liquid"),
    ("Red-sun terrestrial", lambda p: p.size == "terrestrial" and p.sun_colour == "red"),
    ("Many moons", lambda p: p.moons >= 4),
    ("Living world", lambda p: p.life),
    ("Anomaly hunter", lambda p: p.anomaly is not None),
    ("Quiet dwarf", lambda p: p.size == "dwarf" and p.moons == 0),
    ("Blue-sun giant", lambda p: p.size == "giant" and p.sun_colour == "blue"),
]


def contracts_for(seed: str = "today", count: int = 3) -> list[str]:
    """Offer a few contracts; pick one, abandon freely."""
    rng = _rng(f"contracts:{seed}")
    return [name for name, _ in rng.sample(CONTRACTS, min(count, len(CONTRACTS)))]


def check_contract(name: str, planet: Planet) -> bool:
    for contract_name, test in CONTRACTS:
        if contract_name == name:
            return bool(test(planet))
    raise ValueError(f"unknown contract: {name}")
