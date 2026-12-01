# -*- coding: utf-8 -*-
"""gallery_guard —— 昆仑洞天关键帧画廊登记守卫

把画廊页 var FRAMES 关键帧登记长成可执行校验：逐条字段核验
（name=path 基名、URL 白名单、FilePath 解码后与 path 互证、主题非空、
扩展名合法）＋重复登记检出＋批量对账＋HMAC 封印篡改现形，纯标准库。

道统语义 | 工程语义
----------------
关键帧登记闸    -> validate_frames 逐条核验
幽帧探针        -> 幽帧探针（重复登记现形）
三账互证        -> reconcile（登记数组与页面互证）
封印现形        -> seal / verify（HMAC-SHA256，TamperError）
只读巡检        -> audit_html
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from typing import Any, Dict, List, Optional
from urllib.parse import unquote, urlsplit

FRAME_RE = re.compile(r'var\s+FRAMES\s*=\s*(\[.*?\]);', re.S)
ALLOWED_HOST = "www.modelscope.cn"
DATASET_PREFIX = "/api/v1/datasets/"
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")

SEAL_ALGO = "hmac-sha256"


class GuardError(Exception):
    """守卫基础异常。"""


class ValidationError(GuardError):
    """关键帧登记不合格。"""

    def __init__(self, errors: List[str]):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


class ReconcileError(GuardError):
    """页面与登记对账不一致。"""


class TamperError(GuardError):
    """封印校验失败：登记被篡改。"""


def extract_frames(html: str) -> List[Dict[str, Any]]:
    """从画廊 HTML 提取 var FRAMES 数组。"""
    m = FRAME_RE.search(html)
    if not m:
        raise ReconcileError("extract_frames: 页面中未找到 FRAMES 登记")
    data = json.loads(m.group(1))
    if not isinstance(data, list):
        raise ReconcileError("extract_frames: FRAMES 必须为数组")
    return data


def validate_frame(frame: Any) -> List[str]:
    """校验单条关键帧登记，返回错误列表。"""
    errors: List[str] = []
    if not isinstance(frame, dict):
        return ["frame: 必须为对象"]
    name, path, url, theme = frame.get("name"), frame.get("path"), frame.get("url"), frame.get("theme")
    if not isinstance(name, str) or not name:
        errors.append("name: 必须为非空字符串")
    if not isinstance(path, str) or not path:
        errors.append("path: 必须为非空字符串")
    if isinstance(name, str) and isinstance(path, str) and path:
        if not name.lower().endswith(IMG_EXT):
            errors.append("name: 扩展名必须为图片格式")
        if os.path.basename(path) != name:
            errors.append("name: 必须等于 path 基名")
        if not path.lower().endswith(IMG_EXT):
            errors.append("path: 扩展名必须为图片格式")
    if not isinstance(theme, str) or not theme:
        errors.append("theme: 必须为非空字符串")
    if not isinstance(url, str) or not url:
        errors.append("url: 必须为非空字符串")
    else:
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.netloc != ALLOWED_HOST or not parts.path.startswith(DATASET_PREFIX):
            errors.append("url: 必须为 %s 数据集 API 地址" % ALLOWED_HOST)
        else:
            q = dict(pair.split("=", 1) for pair in parts.query.split("&") if "=" in pair)
            fp = q.get("FilePath")
            if fp is None:
                errors.append("url: 缺 FilePath 参数")
            elif isinstance(path, str) and unquote(fp) != path:
                errors.append("url: FilePath 解码后与 path 不一致")
    return errors


def validate_frames(frames: List[Any]) -> List[str]:
    """校验整册关键帧登记：逐条核验＋重复检出。"""
    if not isinstance(frames, list):
        return ["frames: 必须为数组"]
    errors: List[str] = []
    seen_name, seen_path = set(), set()
    for i, fr in enumerate(frames):
        for err in validate_frame(fr):
            errors.append("frame[%d] %s" % (i, err))
        if isinstance(fr, dict):
            n, p = fr.get("name"), fr.get("path")
            if isinstance(n, str):
                if n in seen_name:
                    errors.append("frame[%d]: 重复登记 name=%s" % (i, n))
                seen_name.add(n)
            if isinstance(p, str):
                if p in seen_path:
                    errors.append("frame[%d]: 重复登记 path=%s" % (i, p))
                seen_path.add(p)
    return errors


def stats(frames: List[Dict[str, Any]]) -> Dict[str, Any]:
    """登记摘要：总数与主题分布。"""
    themes: Dict[str, int] = {}
    for fr in frames:
        t = fr.get("theme", "?")
        themes[t] = themes.get(t, 0) + 1
    return {"total": len(frames), "themes": themes, "theme_count": len(themes)}


def reconcile(frames: List[Any], html: Optional[str] = None) -> Dict[str, Any]:
    """三账互证：整册校验；提供 html 时再与页面 FRAMES 原文互证。"""
    problems = validate_frames(frames)
    if problems:
        raise ReconcileError("; ".join(problems))
    if html is not None:
        try:
            page_frames = extract_frames(html)
        except ReconcileError as exc:
            raise ReconcileError(str(exc))
        if page_frames != frames:
            raise ReconcileError("reconcile: 页面 FRAMES 与传入登记不一致")
    out = stats(frames)
    out["ok"] = True
    return out


def _canon(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def seal(payload: Any, key: str) -> Dict[str, str]:
    """对登记册计算 HMAC-SHA256 封印。key 不得为空。"""
    if not key:
        raise GuardError("seal: key 不得为空")
    digest = hmac.new(key.encode("utf-8"), _canon(payload), hashlib.sha256).hexdigest()
    return {"algo": SEAL_ALGO, "digest": digest}


def verify(payload: Any, key: str, sealed: Dict[str, str]) -> None:
    """校验封印；不一致抛 TamperError。"""
    if not isinstance(sealed, dict) or sealed.get("algo") != SEAL_ALGO or "digest" not in sealed:
        raise TamperError("verify: 封印格式不合法")
    expect = seal(payload, key)["digest"]
    if not hmac.compare_digest(expect, str(sealed["digest"])):
        raise TamperError("verify: 封印不匹配，登记已被篡改")


def audit_html(path: str, key: Optional[str] = None) -> Dict[str, Any]:
    """只读审计一个画廊 HTML：提取＋整册校验＋可选封印核验。"""
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()
    frames = extract_frames(html)
    result: Dict[str, Any] = {"path": path}
    try:
        result["reconcile"] = reconcile(frames, html)
    except ReconcileError as exc:
        result["reconcile_error"] = str(exc)
    if key is not None:
        sidecar = path + ".seal"
        if os.path.exists(sidecar):
            with open(sidecar, "r", encoding="utf-8") as f:
                sealed = json.load(f)
            try:
                verify(frames, key, sealed)
                result["seal"] = "ok"
            except TamperError:
                result["seal"] = "tampered"
        else:
            result["seal"] = "missing"
    return result
