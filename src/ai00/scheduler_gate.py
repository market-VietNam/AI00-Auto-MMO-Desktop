from ai00.dispatch import run_mock
from a02_queue import claim, finish

def tick(db, principal, handler):
    row = db.execute("SELECT stopped FROM safety WHERE id=1").fetchone()
    if not row or row[0] != 0:
        return None
    task = claim(db)
    if task is None:
        return None
    # Denied or uncertain claims remain leased for review, never auto-replayed.
    result = run_mock(db, principal, task["store_id"], lambda _: handler(task))
    if not finish(db, task, bool(result)):
        raise RuntimeError("claim expired; review required")
    return task
