from backend.models import SCORED


def compatible(a: dict, b: dict) -> bool:
    """Hard filters: if any fail, these two can never be matched."""
    if a["email"] == b["email"]:
        return False
    if a["room_gender"] != b["room_gender"]:
        return False
    if a["smoker"] and not b["ok_with_smoker"]:
        return False
    if b["smoker"] and not a["ok_with_smoker"]:
        return False
    return True


def directional_score(a: dict, b: dict) -> float:
    """How well B suits A, weighted by what A cares about. Range 0-1."""
    total, weight_sum = 0.0, 0.0
    for k in SCORED:
        w = a["importance"][k]
        similarity = (1 - abs(a[k] - b[k]) / 4) ** 2
        
        total += w * similarity
        weight_sum += w
    return total / weight_sum


def structured_score(a: dict, b: dict) -> float:
    """Mutual score: geometric mean of both directions. Range 0-1."""
    return (directional_score(a, b) * directional_score(b, a)) ** 0.5