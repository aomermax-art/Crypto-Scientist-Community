from pathlib import Path
from tempfile import TemporaryDirectory
from hourly_queue import step

with TemporaryDirectory() as folder:
    path = Path(folder)/"demo.sqlite3"
    p={"mechanism":"synthetic-a","target":"fixture","question":"checkpoint correctness","chunks":3}
    for hour in range(4):
        print(hour, step(path, str(hour), p))
