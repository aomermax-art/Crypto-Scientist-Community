import json
import tempfile
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier
from hourly_queue import connect, digest, step
A={"mechanism":"synthetic-method-a","question":"quality controls","target":"fixture","chunks":3}
B={"mechanism":"synthetic-method-b","question":"different controls","target":"fixture","chunks":1}
class QueueTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"fixture.sqlite3"
    def tearDown(self):
        self.tmp.cleanup()
    def test_resume_and_no_overlap(self):
        self.assertEqual(step(self.db,"2026-01-01T00",A),"PENDING")
        self.assertEqual(step(self.db,"2026-01-01T01",B),"PENDING")
        self.assertEqual(step(self.db,"2026-01-01T02",B),"COMPLETE")
        with closing(connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT count(*) FROM jobs').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT count(*) FROM chunks').fetchone()[0],3)
    def test_duplicate_semantic_and_hour(self):
        self.assertEqual(step(self.db,"0",B),"COMPLETE")
        self.assertEqual(step(self.db,"0",A),"SAME_HOUR_SKIPPED")
        self.assertEqual(step(self.db,"1",dict(B,chunks=2)),"DUPLICATE")
    def test_immutable(self):
        self.assertEqual(step(self.db,"0",A),"PENDING")
        with closing(connect(self.db)) as c:
            with self.assertRaises(Exception):c.execute("UPDATE chunks SET value=0")
            with self.assertRaises(Exception):c.execute("UPDATE jobs SET protocol='fake'")
    def test_no_candidate(self):
        self.assertEqual(step(self.db,"0"),"NO_CANDIDATE")
        self.assertEqual(step(self.db,"0",A),"SAME_HOUR_SKIPPED")
    def test_concurrent_calls_create_one_job_without_duplicate_chunks(self):
        workers=4
        barrier=Barrier(workers)
        def run_once():
            barrier.wait(timeout=10)
            return step(self.db,"concurrent-hour",A)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results=list(pool.map(lambda _:run_once(),range(workers)))
        self.assertEqual(Counter(results),Counter({"PENDING":2,"COMPLETE":1,"SAME_HOUR_SKIPPED":1}))
        with closing(connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT count(*) FROM jobs').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT idx,value FROM chunks ORDER BY idx').fetchall(),[(0,1),(1,4),(2,9)])
            self.assertEqual(c.execute('SELECT count(*) FROM slots').fetchone()[0],1)
    def test_resume_after_interrupted_run_with_committed_chunk(self):
        signature=digest(A)
        with closing(connect(self.db)) as c:
            c.execute('BEGIN IMMEDIATE')
            c.execute("INSERT INTO jobs VALUES (?,?,'PENDING',?)",(signature,json.dumps(A,sort_keys=True),A['chunks']))
            c.execute('INSERT INTO chunks VALUES (?,0,1)',(signature,))
            c.execute('COMMIT')
        self.assertEqual(step(self.db,"recovery-hour",B,chunk_budget=10),"COMPLETE")
        with closing(connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT count(*) FROM jobs').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT idx,value FROM chunks ORDER BY idx').fetchall(),[(0,1),(1,4),(2,9)])
            self.assertEqual(c.execute('SELECT state FROM jobs WHERE signature=?',(signature,)).fetchone()[0],"COMPLETE")
    def test_uncommitted_interrupted_run_leaves_no_partial_job(self):
        signature=digest(A)
        with closing(connect(self.db)) as c:
            c.execute('BEGIN IMMEDIATE')
            c.execute("INSERT INTO jobs VALUES (?,?,'PENDING',?)",(signature,json.dumps(A,sort_keys=True),A['chunks']))
            c.execute('INSERT INTO chunks VALUES (?,0,1)',(signature,))
            c.execute('ROLLBACK')
        self.assertEqual(step(self.db,"recovery-hour",A,chunk_budget=10),"COMPLETE")
        with closing(connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT count(*) FROM jobs').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT idx,value FROM chunks ORDER BY idx').fetchall(),[(0,1),(1,4),(2,9)])
if __name__=="__main__":unittest.main()
