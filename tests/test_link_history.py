import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import link_history as lh


class LinkKeyTests(unittest.TestCase):
    def same(self, a, b):
        return bool(lh.link_keys(a) & lh.link_keys(b))

    def test_same_job_different_addresses(self):
        self.assertTrue(self.same("https://boards.greenhouse.io/6sense/jobs/8304082?gh_jid=8304082",
                                  "https://job-boards.greenhouse.io/6sense/jobs/8304082"))
        self.assertTrue(self.same("https://instacart.careers/job/?gh_jid=8240305",
                                  "https://job-boards.greenhouse.io/instacart/jobs/8240305"))
        self.assertTrue(self.same("https://jobs.ashbyhq.com/Vultr/215bd046-ace9-406b-baf7-5eb6c035bd8c/application",
                                  "https://jobs.ashbyhq.com/vultr/215bd046-ace9-406b-baf7-5eb6c035bd8c?utm_source=linkedin"))
        self.assertTrue(self.same("https://www.example.com/careers/123/",
                                  "https://example.com/careers/123?utm_campaign=x"))
        self.assertTrue(self.same(
            "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite/job/US-CA-Santa-Clara/Senior-SWE_JR2028821",
            "https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite/job/Remote/Senior-SWE_JR2028821"))

    def test_different_jobs(self):
        self.assertFalse(self.same("https://careers.ibm.com/careers/JobDetail?jobId=143027",
                                   "https://careers.ibm.com/careers/JobDetail?jobId=131516"))
        self.assertFalse(self.same("https://job-boards.greenhouse.io/reddit/jobs/8205402",
                                   "https://job-boards.greenhouse.io/reddit/jobs/8205403"))


class HistoryTests(unittest.TestCase):
    def test_record_then_filter(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "posted_links.csv"
            lh.record(["https://job-boards.greenhouse.io/a/jobs/1", "https://jobs.lever.co/b/0f3c2d1e-1111-2222-3333-444455556666"],
                      "08 Dec", path)
            lh.record(["https://example.com/jobs/9"], "09 Dec", path)
            history = lh.load_history(path)
            new, old = lh.split_new([
                "https://boards.greenhouse.io/a/jobs/1?gh_src=abc",   # posted 08 Dec
                "https://example.com/jobs/10",                        # new
                "https://example.com/jobs/10/",                       # same as the one above
                "https://jobs.lever.co/b/0f3c2d1e-1111-2222-3333-444455556666/apply",  # posted 08 Dec
            ], history)
            self.assertEqual(new, ["https://example.com/jobs/10"])
            self.assertEqual(len(old), 3)
            self.assertEqual(path.read_text(encoding="utf-8").splitlines()[0], "tab_name,url")

    def test_no_history_file(self):
        self.assertEqual(lh.load_history(Path(tempfile.gettempdir()) / "does-not-exist.csv"), set())


if __name__ == "__main__":
    unittest.main()
