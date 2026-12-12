def budget(total,failures,slo):
    if type(total) is not int or type(failures) is not int or not 0<=failures<=total or not 0<slo<1:
        raise ValueError("invalid SLO observation")
    allowed=(1-slo)*total
    return allowed,allowed-failures,failures/allowed if total else None
