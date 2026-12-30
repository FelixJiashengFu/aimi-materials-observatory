# 网页与离线阅读 / Site and offline reading

Open [the Chinese page](../docs/index.html) or [the English edition](../docs/en/index.html) from a local checkout. The public site is [here](https://felixjiashengfu.github.io/aimi-materials-observatory/). Every article has a stable filename. Switching languages preserves numbered section anchors. The external links and upstream comparison need network access.

离线使用时保留整个 `docs/` 目录，双击 `index.html`。正文、图、公式、近邻模型和四个交互试验均使用本地资源。点击“检查上游更新”时才向 GitHub 请求当前版本，不使用个人令牌。网站不收集访客数据。

## Build

The published static source is `main:/docs`. Python 3.11+ and Pandoc 3.15 were used to build the site. Equations are rendered as native MathML. The SVG figures are generated directly from numerical evidence. No runtime CDN, analytics or third-party font is required.

```bash
python3 scripts/build_site.py
python3 scripts/verify.py
```

Edit the two READMEs, files under `reports/`, and reviewed evidence. Site layout lives in `scripts/build_site.py`. CSS and browser code live in `docs/assets/site.css` and `docs/assets/site.js`. The generator also rebuilds `REFERENCES.md` and the data figures. Re-run the checks before a publication.

## Interaction checks

Use arrow keys, a pointer or touch on the first Pt site. Highlight Pb2 to distinguish the two neighbors, then reset. The project pages expose the real data behind the scorer, the channel-index mismatch, GP coverage and the Si curvature test. Search the bibliography by title, DOI-related topic, author or formula. A failed live request must yield an unknown state. It must not be interpreted as evidence that no update occurred.

First release QA covered 320, 390, 768, 1024 and 1440 CSS pixels in Chrome. Both language editions were tested. The sources for every calculation are linked from the reports, and the site is built without embedding restricted inputs.
