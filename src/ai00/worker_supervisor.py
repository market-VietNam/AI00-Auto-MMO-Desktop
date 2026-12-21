"""Local mock worker only. No external effects or credential access."""
import multiprocessing as mp
import time

def _mock_worker(pipe, payload):
    try:
        pipe.send({"simulated": True, "store_id": payload["store_id"]})
    finally:
        pipe.close()

def run_supervised(payload, fence, timeout=10, on_exit=None):
    """Return only after child exit and a final fence check."""
    ctx = mp.get_context("spawn")
    receiver, sender = ctx.Pipe(duplex=False)
    child = ctx.Process(target=_mock_worker, args=(sender, payload))
    started = False
    try:
        fence()
        child.start()
        started = True
        sender.close()
        deadline = time.monotonic() + timeout
        while child.is_alive():
            fence()
            if time.monotonic() >= deadline:
                raise TimeoutError("mock worker timeout")
            child.join(0.05)
        child.join()
        fence()
        if child.exitcode != 0 or not receiver.poll():
            raise RuntimeError("mock worker failed")
        return receiver.recv()
    finally:
        if started:
            if child.is_alive():
                child.terminate()
                child.join(2)
            if child.is_alive():
                child.kill()
                child.join(2)
            if child.is_alive():
                raise RuntimeError("worker termination unconfirmed")
            child.close()
            if on_exit is not None:
                on_exit()
        receiver.close()
        sender.close()
