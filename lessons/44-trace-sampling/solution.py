def estimate_error_rate(sample, population):
    import math
    if type(population) is not int or population <= 0:
        raise ValueError("positive population required")
    total, count = 0.0, 0
    for error, p in sample:
        if type(error) is not bool or not math.isfinite(p) or not 0 < p <= 1:
            raise ValueError("invalid observation")
        count += 1
        total += int(error) / p
    if count > population:
        raise ValueError("sample exceeds population")
    return total / population
