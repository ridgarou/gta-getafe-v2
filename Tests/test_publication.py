"""La promoción solo acepta el inventario exacto y los checks correctos del mismo SHA."""

import unittest
from unittest.mock import patch

from Tools.Packaging import publish


class Publication(unittest.TestCase):
    def setUp(self):
        self.commit = "d" * 40
        self.files = {"Getafe-Centro.html": (10, "a" * 64)}
        self.release = {
            "draft": True,
            "prerelease": True,
            "name": publish.TITLE,
            "tag_name": publish.TAG,
            "target_commitish": self.commit,
            "assets": [
                {
                    "name": "Getafe-Centro.html",
                    "size": 10,
                    "state": "uploaded",
                    "digest": "sha256:" + "a" * 64,
                }
            ],
        }

    def test_partial_draft_only(self):
        self.assertEqual(publish.compare_release(self.release, self.commit, self.files), [])
        self.release["assets"].clear()
        self.assertEqual(
            publish.compare_release(self.release, self.commit, self.files, complete=False),
            ["Getafe-Centro.html"],
        )
        with self.assertRaises(ValueError):
            publish.compare_release(self.release, self.commit, self.files)

    def test_refuse_published_mismatch_or_wrong_version(self):
        for delta in [
            {"prerelease": False},
            {"draft": False},
            {"target_commitish": "main"},
            {"tag_name": "v1.0.0"},
            {"assets": self.release["assets"] * 2},
        ]:
            with self.assertRaises(ValueError):
                publish.compare_release(self.release | delta, self.commit, self.files)
        self.release["assets"][0]["digest"] = "sha256:" + "0" * 64
        with self.assertRaises(ValueError):
            publish.compare_release(self.release, self.commit, self.files)

    def test_latest_checks_same_commit_event(self):
        row = {
            "path": "checks.yml",
            "head_sha": self.commit,
            "event": "push",
            "html_url": "https://example.invalid",
            "conclusion": "success",
        }
        self.assertEqual(
            publish.require_checks([row], self.commit, "push", {"checks.yml"}),
            {"checks.yml": row["html_url"]},
        )
        for cases in (
            [],
            [row | {"event": "pull_request"}],
            [row | {"head_sha": "0" * 40}],
            [row | {"conclusion": "failure"}, row],
            [row | {"conclusion": None}],
        ):
            with self.assertRaises(ValueError):
                publish.require_checks(cases, self.commit, "push", {"checks.yml"})

    def test_branch_moved_after_build(self):
        with (
            patch.object(publish, "run", side_effect=[self.commit, ""]),
            patch.object(publish, "api", return_value={"commit": {"sha": "a" * 40}}) as api,
            self.assertRaises(ValueError),
        ):
            publish.main_checks(self.commit)
        api.assert_called_once_with("branches/main")
