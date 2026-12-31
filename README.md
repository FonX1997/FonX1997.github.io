# Feng Li · Academic Homepage

李峰的中英双语学术主页，供 GitHub Pages 发布。

顶部北航与杭研院并列标识使用杭研院官网原图：`https://hzii.buaa.edu.cn/images/logox.png`，本地保存为 `assets/beihang-hzii-logo.png`。

## 通过对话更新网站

本目录已连接 `FonX1997/FonX1997.github.io` 的 `main` 分支。完成一次仓库 Deploy key 写入授权后，可以直接在 Codex 中描述修改需求，由助手修改、检查并推送，GitHub Pages 自动重新发布。具体维护步骤见 `AGENTS.md`。

例如：“把这篇新论文加入论文列表，并更新线上主页”“首页优先展示平行控制研究”“更新中英文简介，并发布”。如需先看效果，可以明确说“先给我预览”。

## 发布到 GitHub Pages

1. 登录账号 **FonX1997**，创建公开仓库 **FonX1997.github.io**。
2. 将本目录中的文件和文件夹上传到仓库根目录。根目录应直接看到 `index.html`，同时保留 `assets` 目录及其中的文件。
3. 在仓库 **Settings → Pages** 中，选择 **Deploy from a branch**，分支选择 **main**，目录选择 **/ (root)**，点击 **Save**。
4. 等待 GitHub 完成发布后访问 **https://fonx1997.github.io/**。

## 页面与内容

- `index.html`：个人简介、研究方向列表、科研项目、代表作、教育经历、学术服务。
- 首页五篇代表作依次为 SCIS、IEEE TSMCS、IEEE TFS、IEEE TIM、Applied Soft Computing，展示顺序在 `tools/build_site.py` 的 `selected_order` 中维护。
- 首页论文及 ISA 论文的标题链接到出版社官方文章页，已分配 DOI 的论文下方独立显示可点击的 DOI；官方文章地址在 `tools/collect_publications.py` 的 `PUBLISHER_URL_OVERRIDES` 中维护。
- `research.html`：研究方向详述及相关论文。
- `publications.html`：15 篇第一／通讯作者论文，支持检索、年份筛选、BibTeX 复制与下载。
- 网站不提供个人简历 PDF 下载；原始中英文简历保留在本地，作为资料参考。
- `data/publications.json`：论文信息，分区和 IF 使用论文首次在线发表时已发布的最新 JCR，尚未上线时暂按录用时的 JCR 列示。按 JIF 取各学科最高分区，与中文版简历保持一致。公开 DOI 的作者及卷页元数据已通过 Crossref 核对，SCIS 按期刊官网记录。
- `data/coauthored_publications.json`：仅计入 SCI 总数的合作作者论文记录，保存正式发表信息及作者顺序，不并入第一／通讯作者代表作列表。
- `tools/build_site.py`：使用 Python 标准库重新生成全部页面与 BibTeX 文件。

本次核对的 15 篇第一或通讯作者论文均为 JCR Q1。按 JIF 数据年份分组，2022 年为 TIM、AQT，2023 年为 iScience、Nonlinear Dynamics、Control Engineering Practice 的 2025 年论文，2024 年为 Measurement、Fundamental Research，2025 年为另外 8 篇。AQT 取光学学科的 Q1。上述分区统计仅涵盖所列 15 篇，包括 SCI 论文 14 篇及单列的 Fundamental Research 论文 1 篇。

无需安装依赖或运行框架。直接访问已生成的 HTML 即可；BibTeX 复制功能在 localhost 或 HTTPS 下可用。

同时维护网页与中英文简历时，可在本地运行 `python3 tools/check_cv.py` 核对作者顺序、题名、期刊、卷期、页码、文章编号、DOI 及指标。脚本只读取相邻的简历工程，不会将简历写入网站。

更新数据后，在本目录运行 `python3 tools/build_site.py` 并重新上传生成的页面、`assets/publications.js` 和 BibTeX 文件。头像为 `assets/portrait.jpg`。

IJSS 已于 2026 年 11 月 6 日在线发表，DOI 为 10.1080/00207721.2026.2756564，页码 1–24，尚无卷期；ASC 使用 2027 年卷期年份。页面不含占位链接或虚构学术信息。

2026 年 12 月 1 日新增接收论文：ISA Transactions 的 PIRR-LADRC（通讯作者），列入论文列表；Neurocomputing 的 PCRT-AKF: Physics-Constrained Residual Transformer Enhanced Adaptive Kalman Filter with Structured Noise Covariance Attribution in Optical Levitation Systems（共同作者），仅计入 SCI 总数。SCI 总数由 20 增至 22 篇，第一／通讯作者 SCI 论文由 12 增至 13 篇；另有 Fundamental Research 第一作者论文 1 篇，故本页列出 14 篇。

ISA Transactions 的 PIRR-LADRC 已于 2026 年 12 月 2 日在线发表，DOI 为 10.1016/j.isatra.2026.12.001，尚无卷期及页码；作者及 DOI 已核对 Crossref，在线发表日期核对于 Elsevier 出版社 API。通讯作者标注及论文排序保持不变，论文总数不重复增加。期刊指标为 JCR Q1、IF 6.6，影响因子核对于 [Elsevier 期刊页面](https://shop.elsevier.com/journals/isa-transactions/0019-0578)。

Neurocomputing 的 PCRT-AKF 已于 2026 年 12 月 8 日在线发表，DOI 为 [10.1016/j.neucom.2026.135936](https://doi.org/10.1016/j.neucom.2026.135936)，文章编号为 135936，尚无卷期。作者依次为 Qi Zheng、Wenfeng Fan、Feng Li、Jian Wu、Pengxu Zhu、Wei Quan，李峰为第三作者；作者顺序及 DOI 已核对 Crossref，在线发表日期核对 Elsevier 出版社 API。本篇此前已按接收计入 SCI 总数，正式发表不重复增加：SCI 总数仍为 22 篇，其中第一作者 11 篇、通讯作者 2 篇；另有 Fundamental Research 第一作者论文 1 篇。中英文简历中的统计口径保持一致，无需调整数量。

[IEEE TIM 合著论文](https://ieeexplore.ieee.org/document/11826073)于 2026 年 12 月 4 日在线发表（Early Access），李峰为第四作者。[DOI](https://doi.org/10.1109/TIM.2026.3760127) 与作者顺序已核对 IEEE Xplore 和 Crossref。本篇仅计入 SCI 总数，累计 23 篇。第一或通讯作者论文列表仍为 14 篇。正式分配卷期时沿用此记录。

2026 年 12 月，Control Engineering Practice 录用棱镜分光比稳定控制论文（记录 `cep-mpc`），李峰为第三署名、通讯作者。该文暂按录用时的 [2025 JCR 指标](https://www.iit.comillas.edu/publicacion/info_revista/en/61/Control_Engineering_Practice) 标注 Q1、IF 5.3。上线后更新该记录，不重复计数。累计发表及录用 SCI 论文 24 篇，其中第一作者 11 篇、通讯作者 3 篇。另列 Fundamental Research 第一作者论文 1 篇。

[Measurement Science and Technology 合著论文](https://iopscience.iop.org/article/10.1088/1361-6501/aecebe)的录用稿于 2026 年 12 月 15 日上线。李峰为第四作者，此文仅计入 SCI 总数。累计发表及录用 SCI 论文 25 篇，其中第一作者 11 篇、通讯作者 3 篇。另列 Fundamental Research 第一作者论文 1 篇，第一或通讯作者论文列表仍为 15 篇。正式版本上线后沿用 `mst-saddle-heater` 记录，不重复计数。

补录 2026 年的 [Science China Information Sciences 合著论文](https://www.sciengine.com/SCIS/doi/10.1007/s11432-026-4965-x)，李峰为[第四作者](https://files.sciengine.com/pdfs/1674-733X/614E620A6F6F45839176AEBA3BDE0286-mark.pdf#page=1)。SCI 期刊论文累计 26 篇，其中第一作者 11 篇、通讯作者 3 篇。第一或通讯作者论文列表仍为 15 篇，含另列的 Fundamental Research 论文 1 篇。
