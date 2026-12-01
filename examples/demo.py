# -*- coding: utf-8 -*-
"""examples/demo.py —— 画廊关键帧登记守卫演示（路径自举）。"""

import json
import os
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import gallery_guard as g

BASE = "https://www.modelscope.cn/api/v1/datasets/zongyuanroot/zongyuan-character-keyframes/repo?Revision=master&FilePath="
FRAME = {"name": "K01_a.jpg", "path": "dir/K01_a.jpg", "url": BASE + quote("dir/K01_a.jpg"), "theme": "九天玄女"}

if __name__ == "__main__":
    print("validate:", g.validate_frames([FRAME]) or "通过")
    html = "<script>var FRAMES = %s;</script>" % json.dumps([FRAME], ensure_ascii=False)
    print("reconcile:", g.reconcile([FRAME], html))
    sealed = g.seal([FRAME], "demo")
    g.verify([FRAME], "demo", sealed)
    print("seal/verify: ok")
