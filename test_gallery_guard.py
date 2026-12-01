# -*- coding: utf-8 -*-
"""gallery_guard 单元测试（≥12 测）。"""

import json
import os
import sys
import unittest
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gallery_guard as g

BASE = "https://www.modelscope.cn/api/v1/datasets/zongyuanroot/zongyuan-character-keyframes/repo?Revision=master&FilePath="


def mk(name="K01_a.jpg", path="dir/K01_a.jpg", theme="九天玄女", url=None):
    if url is None:
        url = BASE + quote(path)
    return {"name": name, "path": path, "url": url, "theme": theme}


HTML_TMPL = "<html><script>var FRAMES = %s;</script></html>"


class TestValidateFrame(unittest.TestCase):
    def test_01_valid_frame(self):
        self.assertEqual(g.validate_frame(mk()), [])

    def test_02_name_not_basename(self):
        errs = g.validate_frame(mk(name="K02_b.jpg"))
        self.assertTrue(any("基名" in e for e in errs))

    def test_03_bad_ext(self):
        errs = g.validate_frame(mk(name="K01_a.gif", path="dir/K01_a.gif"))
        self.assertTrue(any("扩展名" in e for e in errs))

    def test_04_empty_theme(self):
        errs = g.validate_frame(mk(theme=""))
        self.assertTrue(any("theme" in e for e in errs))

    def test_05_url_wrong_host(self):
        errs = g.validate_frame(mk(url="https://evil.example.com/api/v1/datasets/x?FilePath=" + quote("dir/K01_a.jpg")))
        self.assertTrue(any("数据集 API" in e for e in errs))

    def test_06_url_missing_filepath(self):
        errs = g.validate_frame(mk(url="https://www.modelscope.cn/api/v1/datasets/r/repo?Revision=master"))
        self.assertTrue(any("FilePath" in e for e in errs))

    def test_07_filepath_mismatch(self):
        errs = g.validate_frame(mk(url=BASE + quote("other/K01_a.jpg")))
        self.assertTrue(any("不一致" in e for e in errs))

    def test_08_filepath_encoded_ok(self):
        u = BASE + quote("dir_中文/K01_帧.jpg")
        self.assertEqual(g.validate_frame(mk(name="K01_帧.jpg", path="dir_中文/K01_帧.jpg", url=u)), [])


class TestValidateFramesAndReconcile(unittest.TestCase):
    def test_09_batch_ok(self):
        frames = [mk(), mk(name="K02_b.jpg", path="dir/K02_b.jpg", theme="神女·创世")]
        self.assertEqual(g.validate_frames(frames), [])

    def test_10_duplicate_name(self):
        errs = g.validate_frames([mk(), mk()])
        self.assertTrue(any("重复登记" in e for e in errs))

    def test_11_stats(self):
        out = g.stats([mk(), mk(name="K02_b.jpg", path="dir/K02_b.jpg", theme="神女·创世")])
        self.assertEqual(out["total"], 2)
        self.assertEqual(out["theme_count"], 2)

    def test_12_reconcile_with_html(self):
        frames = [mk()]
        html = HTML_TMPL % json.dumps(frames, ensure_ascii=False)
        self.assertTrue(g.reconcile(frames, html)["ok"])

    def test_13_reconcile_page_mismatch(self):
        frames = [mk()]
        html = HTML_TMPL % json.dumps([mk(name="K09_x.jpg", path="d/K09_x.jpg")], ensure_ascii=False)
        with self.assertRaises(g.ReconcileError):
            g.reconcile(frames, html)

    def test_14_reconcile_invalid_frame(self):
        with self.assertRaises(g.ReconcileError):
            g.reconcile([mk(theme="")])


class TestSealAndAudit(unittest.TestCase):
    def test_15_seal_verify_roundtrip(self):
        payload = [mk()]
        self.assertIsNone(g.verify(payload, "k1", g.seal(payload, "k1")))

    def test_16_tamper_detected(self):
        payload = [mk()]
        sealed = g.seal(payload, "k1")
        payload[0]["theme"] = "被改"
        with self.assertRaises(g.TamperError):
            g.verify(payload, "k1", sealed)

    def test_17_extract_missing(self):
        with self.assertRaises(g.ReconcileError):
            g.extract_frames("<html></html>")

    def test_18_audit_html_with_seal(self):
        import tempfile
        frames = [mk()]
        html = HTML_TMPL % json.dumps(frames, ensure_ascii=False)
        fd, path = tempfile.mkstemp(suffix=".html")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(html)
            with open(path + ".seal", "w", encoding="utf-8") as f:
                json.dump(g.seal(frames, "kx"), f)
            out = g.audit_html(path, key="kx")
            self.assertEqual(out["seal"], "ok")
            self.assertNotIn("reconcile_error", out)
        finally:
            os.unlink(path)
            if os.path.exists(path + ".seal"):
                os.unlink(path + ".seal")


if __name__ == "__main__":
    unittest.main()
