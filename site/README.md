# 网页与离线阅读 / Site and offline reading

Open [the Chinese page](../docs/index.html) or [the English edition](../docs/en/index.html) from a local checkout. The public site is [here](https://felixjiashengfu.github.io/aimi-materials-observatory/). Every article has a stable filename. Switching languages preserves numbered section anchors. The external links and upstream comparison need network access.

离线使用时保留整个 `docs/` 目录，双击 `index.html`。正文、图、公式、近邻模型、四个交互试验和两项跨项目实验均使用本地资源。点击“检查上游更新”时才向 GitHub 请求当前版本，不使用个人令牌。网站不收集访客数据。

## Build

The published static source is `main:/docs`. Python 3.11+ and Pandoc 3.8 or newer build the site, and both tested releases (3.8 and 3.15) give identical pages. Equations are rendered as native MathML. The SVG figures are generated directly from numerical evidence. No runtime CDN, analytics or third-party font is required.

```bash
python3 scripts/build_site.py
python3 scripts/verify.py --rebuild
```

Edit the two READMEs, files under `reports/`, and reviewed evidence. Site layout lives in `scripts/build_site.py` and `scripts/interactive.py`. The experiment pages share `study.css` and `study.js` and load one study script each. CSS and browser code live in `docs/assets/site.css` and `docs/assets/site.js`. The generator also rebuilds `REFERENCES.md` and the data figures. Re-run the checks before a publication. GitHub Actions repeats them on every push to `main` and on pull requests.

## Colors and figures

The page follows the system color scheme. The header button overrides it and remembers the choice in the browser. Every color is a token at the top of `site.css`, and each has one job. A green circle is a measurement, an orange square is a prediction, and gray bars give context.

`scripts/figures.py` writes each data figure for two languages and two color schemes, for example `family-zh-dark.svg`. Use a `<picture>` element in Markdown so that GitHub and the site pick the matching version. `scripts/glances.py` draws the small charts on the home page from the same evidence.

The share card and the README screenshots are raster files. Refresh them after a visual change with the browser packages described below:

```bash
NODE_PATH="$PWD/local/browser/node_modules" node site/render-images.cjs
```

## Interaction checks

Use arrow keys, a pointer or touch on the first Pt site. Highlight Pb2 to distinguish the two neighbors, then reset. The project pages expose the real data behind the scorer, the channel-index mismatch, GP coverage and the Si curvature test. Search the bibliography by title, DOI-related topic, author or formula. A failed live request must yield an unknown state. It must not be interpreted as evidence that no update occurred.

First release QA covered 320, 390, 768, 1024 and 1440 CSS pixels in Chrome. Both language editions were tested. The sources for every calculation are linked from the reports, and the site is built without embedding restricted inputs.

## 第二期实验室 / Interactive studies

- [原子排布](../docs/ordering.html) · [Site ordering](../docs/en/ordering.html). Pick one Pb and one Bi, undo, or enter a four-digit hexadecimal ID. A plot uses the actual two fractional layers. The selection keeps exactly eight of each species. Compare all 12,870 assignments or one representative from each of 1,674 symmetry orbits.
- [模型对照](../docs/benchmark.html) · [Model comparison](../docs/en/benchmark.html). Switch between posterior targets, models, seven fixed subsets and six nominal levels. The experiment page reports all six ranking probabilities, their covariance and paired errors.
- 当前 CIF 按 P1 显式列出 20 个位点，保留原始晶格和固定坐标。它是所选排布的模型输入。两种只替换单组特征的对照都不会修改 CIF。排布 CSV 导出当前计数方式和特征模式的全部记录。对照 CSV 导出所选分组的七种方法及三种后续成分的预测。
- All data are local. Sharing copies the selected control values into the URL. An offline link refers to the same file path on that computer. Share the deployed page URL to send a view to another device. Changing language preserves the current assignment and controls.

For a local mirror with the repository’s source files, run `python3 scripts/export_offline.py local/reader` into a new directory and open `local/reader/index.html`. Links to this project’s Markdown, experiment scripts and JSON records then resolve locally. External publications and live checks still require a connection. The export excludes environments, model weights, external CIFs and Git metadata.

## Browser verification

Node.js, Playwright, axe-core and a Chromium browser are optional test dependencies. The static site itself has no JavaScript package installation step. From the repository root after building the pages, install test packages into the ignored local directory. An installed Chrome or Chromium executable can be supplied through `CHROME_PATH`.

```bash
npm install --prefix local/browser --no-save playwright axe-core
local/browser/node_modules/.bin/playwright install chromium
NODE_PATH="$PWD/local/browser/node_modules" node site/check-browser.cjs
```

Set `DOC_ROOT` to the exported reader path to test that version instead. Set `WIDTHS=1440,390` to check only some widths. Set `QA_DIR` to a temporary directory to retain test screenshots and CSV/CIF downloads. The suite loads 18 pages at 320, 390, 768, 1024 and 1440 CSS pixels. It checks keyboard controls, invalid composition rejection, undo, the matched input pair, classification cutoff, language switching, downloads, static fallbacks, DOI search, and an intentionally inconclusive mocked version query. Accessibility runs cover both color schemes and use a local test origin backed by the same files so the scanner can inspect stylesheets. The live comparison is a separate request through `scripts/check_updates.py`.

## 中文简报 / Chinese print edition

[排版源文件](brief.typ) 使用本库的 JSON 和 SVG。简报四页包括家族排序、预测区间、排布对照和坐标取整的影响。用 Typst 0.15.1、PingFang SC、Songti SC、Arial 和 Georgia 排版。其他系统可在文件开头修改字体映射，再核对页数和断行。

From the repository root run `typst compile --root . site/brief.typ local/brief.pdf` after creating the ignored `local/` directory. The four-page edition reads the study evidence and vector figures directly. Rebuild the website before rendering the brief after data changes.
