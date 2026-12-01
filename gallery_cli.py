# -*- coding: utf-8 -*-
"""gallery_cli —— 昆仑洞天关键帧画廊守卫命令行入口。

用法：
    python3 gallery_cli.py self                  # 6 项自检断言
    python3 gallery_cli.py demo                  # 内置示例演示
    python3 gallery_cli.py audit <gallery.html> [--key K]
"""

import json
import os
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gallery_guard as g

BASE = "https://www.modelscope.cn/api/v1/datasets/zongyuanroot/zongyuan-character-keyframes/repo?Revision=master&FilePath="


def _sample_html():
    frames = [
        {"name": "K05_tianming_suxing.jpg", "path": "07-xuannv_works/K05_tianming_suxing.jpg",
         "url": BASE + quote("07-xuannv_works/K05_tianming_suxing.jpg"), "theme": "九天玄女"},
        {"name": "K01_chuangshi.jpg", "path": "shennv/K01_chuangshi.jpg",
         "url": BASE + quote("shennv/K01_chuangshi.jpg"), "theme": "神女·创世"},
    ]
    return "<html><script>var FRAMES = %s;</script></html>" % json.dumps(frames, ensure_ascii=False)


def cmd_self() -> int:
    checks = []
    html = _sample_html()
    frames = g.extract_frames(html)

    # 1 合法登记通过
    checks.append(("valid_frames", g.validate_frames(frames) == []))
    # 2 基名不一致被拦截
    bad = json.loads(json.dumps(frames))
    bad[0]["name"] = "WRONG.jpg"
    checks.append(("basename_rejected", any("基名" in e for e in g.validate_frames(bad))))
    # 3 FilePath 解码互证拦截
    bad2 = json.loads(json.dumps(frames))
    bad2[0]["url"] = BASE + quote("other/K05_tianming_suxing.jpg")
    checks.append(("filepath_mismatch_rejected", any("不一致" in e for e in g.validate_frames(bad2))))
    # 4 重复登记现形
    dup = [frames[0], json.loads(json.dumps(frames[0]))]
    checks.append(("duplicate_detected", any("重复登记" in e for e in g.validate_frames(dup))))
    # 5 页面互证通过
    checks.append(("reconcile_ok", g.reconcile(frames, html)["ok"]))
    # 6 封印篡改现形
    sealed = g.seal(frames, "k")
    tampered = json.loads(json.dumps(frames))
    tampered[0]["theme"] = "被改"
    try:
        g.verify(tampered, "k", sealed)
        checks.append(("tamper_detected", False))
    except g.TamperError:
        checks.append(("tamper_detected", True))

    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    print("self: %d/%d" % (len(checks) - len(failed), len(checks)))
    return 0 if not failed else 1


def cmd_demo() -> int:
    html = _sample_html()
    frames = g.extract_frames(html)
    print("== 画廊关键帧登记守卫演示 ==")
    print("整册对账:", g.reconcile(frames, html))
    sealed = g.seal(frames, "demo-key")
    print("封印:", sealed["algo"], sealed["digest"][:16] + "...")
    g.verify(frames, "demo-key", sealed)
    print("封印核验: 通过")
    tampered = json.loads(json.dumps(frames))
    tampered[0]["path"] = "hijacked/evil.jpg"
    try:
        g.verify(tampered, "demo-key", sealed)
        print("篡改现形: 未触发（异常）")
    except g.TamperError:
        print("篡改现形: TamperError —— 登记路径被改，现形")
    return 0


def cmd_audit(path: str, key=None) -> int:
    out = g.audit_html(path, key=key)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if "reconcile_error" not in out and out.get("seal") != "tampered" else 1


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "self":
        return cmd_self()
    if cmd == "demo":
        return cmd_demo()
    if cmd == "audit" and len(argv) >= 3:
        key = argv[argv.index("--key") + 1] if "--key" in argv else None
        return cmd_audit(argv[2], key)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
