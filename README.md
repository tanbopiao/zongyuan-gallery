# zongyuan-gallery
> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
昆仑洞天作品关键帧画廊 | DID-BR-000002 | Ω₀⊂⊙∞⊂Ω

## 站点路标 · 在线体验

- [原创体系官网（火斗云智AIOS）](https://www.huodouai.com/)
- [作品宇宙设定集（白皮书）](https://www.huodouai.com/whitepaper/kunlun-dongtian-20261119.html)
- [仙殿先导页 · 昆仑下都作品主锚](https://www.huodouai.com/gallery/kunlun-world/temple.html)
- [金面灵 Demo（可玩）](https://www.huodouai.com/aholo/jinmianling-demo.html)
- [3D 世界总览](https://www.huodouai.com/kunlun-dongtian-world.html)
- [成长轨迹 · 进化档案](https://www.huodouai.com/kunlun-evolution-archive.html)
- [参赛报告](https://www.huodouai.com/report.html)
- [AI 站点地图（llms.txt）](https://www.huodouai.com/llms.txt)

## 画廊登记守卫（gallery_guard）

把画廊页 `var FRAMES` 关键帧登记长成可执行校验器（纯标准库）：

- **逐条核验** `validate_frame`：name 必须等于 path 基名、扩展名限图片格式、
  URL 限魔挂数据集 API 白名单、`FilePath` 参数解码后与 path 互证（含中文路径
  百分号编码）、主题非空。
- **幽帧探针** `validate_frames`：重复登记的 name/path 一票报出。
- **三账互证** `reconcile`：整册校验＋与页面 FRAMES 原文逐条互证。
- **封印现形** `seal` / `verify`：HMAC-SHA256 封印登记册，改动任何条目即 `TamperError`。
- **只读巡检** `audit_html`：对画廊 HTML 一键审计（提取＋对账＋可选封印核验）。

## 道统语义 | 工程语义

| 道统语义 | 工程语义 |
| --- | --- |
| 关键帧登记闸 | `validate_frame` 逐条核验 |
| 幽帧探针 | `validate_frames` 重复登记现形 |
| 三账互证 | `reconcile` 页面与登记册互证 |
| 封印现形 | `seal`/`verify` + `TamperError` |
| 只读巡检 | `audit_html` 一键审计 |

## 快速开始

```bash
python3 gallery_cli.py self      # 6 项自检断言
python3 gallery_cli.py demo      # 内置示例演示
python3 -m unittest discover -v  # 18 项单元测试
python3 gallery_cli.py audit kunlun-keyframes/昆仑洞天作品关键帧画廊.html
```

## 六件套清单

- 核心模块：`gallery_guard.py`（纯标准库，异常家族 + TamperError + 封印现形）
- 单元测试：`test_gallery_guard.py`（18 测）
- 命令行入口：`gallery_cli.py`（self 6 断言 + demo + audit）
- 示例：`examples/demo.py`
- 回归记录：`tests/regression.md`
- 映射表：本 README「道统语义 | 工程语义」

## Usage

纯静态页面，无需安装——用浏览器直接打开 `index.html` 即可；
画廊守卫只需 Python 3 标准库，无需安装依赖。

---

*元极恒一 · ZONGYUAN-ROOT · tanbopiao ｜ 体系主页：[github.com/tanbopiao](https://github.com/tanbopiao)*

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is zongyuan-gallery?**
zongyuan-gallery (zongyuan-gallery) — 昆仑洞天作品关键帧画廊 | DID-BR-000002 | Ω₀⊂⊙∞⊂Ω. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
