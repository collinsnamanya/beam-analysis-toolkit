"""
Load type definitions for beam analysis.
Uses dataclasses for clean, immutable load representations.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class ForceLoad:
    """Concentrated force applied at a point."""
    position: float
    horizontal_component: float
    vertical_component: float


@dataclass(frozen=True)
class MomentLoad:
    """Concentrated moment applied at a point."""
    position: float
    magnitude: float


@dataclass(frozen=True)
class UniformLoad:
    """Uniformly distributed load over a segment."""
    start_position: float
    end_position: float
    intensity: float


@dataclass(frozen=True)
class TaperedLoad:
    """Linearly varying distributed load."""
    start_position: float
    end_position: float
    start_intensity: float
    end_intensity: float