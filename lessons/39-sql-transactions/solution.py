def debit(db, op, amount):
    if type(amount) is not int or amount <= 0 or not op:
        raise ValueError("invalid debit")
    db.execute("BEGIN IMMEDIATE")
    try:
        old = db.execute("SELECT amount FROM operations WHERE id=?", (op,)).fetchone()
        if old is not None:
            if old[0] != amount:
                raise ValueError("conflicting operation")
            db.commit()
            return True
        cur = db.execute("UPDATE account SET balance=balance-? WHERE id=1 AND balance>=?", (amount, amount))
        if cur.rowcount != 1:
            db.rollback()
            return False
        db.execute("INSERT INTO operations VALUES (?,?)", (op, amount))
        db.commit()
        return True
    except BaseException:
        db.rollback()
        raise
