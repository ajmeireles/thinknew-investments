import datetime
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    from scripts.workos_qa_lifecycle import cleanup_id, QA_EMAIL


class LifecycleTest(unittest.TestCase):
    def test_exact_owner(self):
        now=datetime.datetime.now(datetime.UTC)
        u={"email":QA_EMAIL,"first_name":"ThinkNew","last_name":"QA-123-1","id":"user_FIXTURE","created_at":now.isoformat()}
        self.assertEqual(cleanup_id(u,"QA-123-1",now.timestamp()-1),"user_FIXTURE")
        for change in [{"email":"other@example.invalid"},{"last_name":"QA-124-1"},{"id":"../other"},{"first_name":"Other"}]:
            with self.assertRaises(ValueError):
                cleanup_id({**u,**change},"QA-123-1",now.timestamp()-1)
        with self.assertRaises(ValueError):
            cleanup_id(u,"QA-123-1",now.timestamp()+1)
