import tempfile
import unittest
from pathlib import Path
from hourly_queue import connect, step
from contextlib import closing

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
if __name__=="__main__":unittest.main()
