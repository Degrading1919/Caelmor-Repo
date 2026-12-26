# Shared JSON records that several builds may update at the same time.
import json, os, time
def merge(path, new, deep=False):
    """Read, update and write a JSON object under a lock; deep merges the inner objects too."""
    lock = path + '.lock'
    for _ in range(600):
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
        except (FileExistsError, PermissionError): time.sleep(.05)
    try:
        D = json.load(open(path)) if os.path.exists(path) else {}
        for k, v in new.items(): D[k] = {**D.get(k, {}), **v} if deep and isinstance(v, dict) else v
        json.dump(dict(sorted(D.items())), open(path + '.tmp', 'w'), indent=1); os.replace(path + '.tmp', path); return D
    finally: os.remove(lock)
