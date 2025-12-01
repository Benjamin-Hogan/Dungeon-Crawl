"""
Weighted randomization utilities for character generation
"""

import random
from typing import List, Dict, Any, Tuple, Optional


def weighted_choice(choices: List[Tuple[Any, float]]) -> Any:
    """
    Select from weighted choices
    Args:
        choices: List of (item, weight) tuples
    Returns:
        Selected item
    """
    if not choices:
        return None

    items, weights = zip(*choices)
    return random.choices(items, weights=weights, k=1)[0]


def weighted_dict_choice(choices: Dict[Any, float]) -> Any:
    """
    Select from weighted dictionary
    Args:
        choices: Dictionary of {item: weight}
    Returns:
        Selected item
    """
    if not choices:
        return None

    return weighted_choice(list(choices.items()))


def random_in_range(min_val: int, max_val: int, bias: str = "normal") -> int:
    """
    Generate random integer in range with optional bias
    Args:
        min_val: Minimum value
        max_val: Maximum value
        bias: 'low', 'normal', 'high', or 'extreme'
    Returns:
        Random integer
    """
    if bias == "low":
        # Bias toward lower values
        return int(min_val + (max_val - min_val) * (random.random() ** 2))
    elif bias == "high":
        # Bias toward higher values
        return int(min_val + (max_val - min_val) * (1 - (1 - random.random()) ** 2))
    elif bias == "extreme":
        # Bias toward extremes
        if random.random() < 0.5:
            return int(min_val + (max_val - min_val) * 0.2)
        else:
            return int(min_val + (max_val - min_val) * 0.8)
    else:
        # Normal distribution
        return random.randint(min_val, max_val)


def gaussian_in_range(min_val: int, max_val: int, mean: Optional[float] = None,
                      std_dev: Optional[float] = None) -> int:
    """
    Generate random integer using Gaussian distribution
    Args:
        min_val: Minimum value
        max_val: Maximum value
        mean: Mean (defaults to midpoint)
        std_dev: Standard deviation (defaults to range/6)
    Returns:
        Random integer clamped to range
    """
    if mean is None:
        mean = (min_val + max_val) / 2
    if std_dev is None:
        std_dev = (max_val - min_val) / 6

    value = random.gauss(mean, std_dev)
    return int(max(min_val, min(max_val, value)))


def select_n_random(items: List[Any], n: int, unique: bool = True) -> List[Any]:
    """
    Select n random items from list
    Args:
        items: List of items to select from
        n: Number of items to select
        unique: If True, items won't repeat
    Returns:
        List of selected items
    """
    if not items:
        return []

    n = min(n, len(items)) if unique else n

    if unique:
        return random.sample(items, n)
    else:
        return random.choices(items, k=n)


def select_n_weighted(items: List[Tuple[Any, float]], n: int) -> List[Any]:
    """
    Select n items with weighted probability
    Args:
        items: List of (item, weight) tuples
        n: Number of items to select
    Returns:
        List of selected items
    """
    if not items:
        return []

    selected = []
    for _ in range(n):
        choice = weighted_choice(items)
        if choice is not None:
            selected.append(choice)

    return selected


def random_float(min_val: float = 0.0, max_val: float = 1.0) -> float:
    """Generate random float in range"""
    return min_val + (max_val - min_val) * random.random()


def coin_flip(probability: float = 0.5) -> bool:
    """Return True with given probability"""
    return random.random() < probability


def roll_dice(num_dice: int, num_sides: int) -> int:
    """Simulate dice roll (e.g., 3d6)"""
    return sum(random.randint(1, num_sides) for _ in range(num_dice))


def percentile() -> int:
    """Roll percentile (1-100)"""
    return random.randint(1, 100)


def apply_variation(base_value: int, variation_percent: float = 0.2) -> int:
    """
    Apply random variation to a base value
    Args:
        base_value: The base value
        variation_percent: Percentage variation (0.2 = ±20%)
    Returns:
        Varied value
    """
    variation = int(base_value * variation_percent)
    return base_value + random.randint(-variation, variation)


def pick_from_distribution(distribution: Dict[str, float]) -> str:
    """
    Pick from a probability distribution
    Args:
        distribution: Dict of {option: probability}
    Returns:
        Selected option
    """
    # Normalize probabilities
    total = sum(distribution.values())
    normalized = {k: v/total for k, v in distribution.items()}

    return weighted_dict_choice(normalized)
