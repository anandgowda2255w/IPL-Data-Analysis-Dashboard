"""Positions for the season chart, so the template only has to draw it."""

WIDTH, HEIGHT = 1000, 240
LEFT, RIGHT, TOP, BOTTOM = 70, 30, 30, 34


def season_chart(seasons: list[int], values: dict[int, float]) -> dict:
    """A line over the seasons, broken where the team didn't play."""
    if not values:
        return {}
    low, high = int(min(values.values()) // 20 * 20), int(-(-max(values.values()) // 20) * 20)
    high = max(high, low + 20)
    step = (WIDTH - LEFT - RIGHT) / max(len(seasons) - 1, 1)
    y = lambda v: round(TOP + (high - v) / (high - low) * (HEIGHT - TOP - BOTTOM), 1)

    points = [{"season": s, "value": round(values[s]), "x": round(LEFT + i * step, 1), "y": y(values[s])}
              if s in values else None for i, s in enumerate(seasons)]
    path, pen_up = "", True
    for p in points:
        if p:
            path += f"{'M' if pen_up else 'L'}{p['x']} {p['y']}"
        pen_up = not p
    return {"width": WIDTH, "height": HEIGHT, "path": path, "points": [p for p in points if p], "slot": round(step, 1),
            "half": round(step / 2, 1), "lines": [{"value": v, "y": y(v)} for v in range(low, high + 1, 20)]}
