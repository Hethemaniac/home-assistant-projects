"""Group simultaneous outages after consecutive failures in synthetic samples."""


def replay(samples, threshold=2):
    if threshold < 1:
        raise ValueError("Threshold must be positive")
    missed = {}
    for tick, sample in enumerate(samples):
        down = []
        for node, ok in sample.items():
            missed[node] = 0 if ok else missed.get(node, 0) + 1
            if missed[node] == threshold:
                down.append(node)
        if down:
            yield tick, sorted(down)


if __name__ == "__main__":
    samples = [dict(A=False, B=True), dict(A=True, B=True),
               dict(A=False, B=False), dict(A=False, B=False),
               dict(A=False, B=False), dict(A=True, B=True)]
    alerts = list(replay(samples))
    assert alerts == [(3, ["A", "B"])]
    print("Grouped alerts:", alerts)
