"""MkDocs hook: 매뉴얼 페이지로 연결되는 QR 코드를 빌드 시 생성합니다.

- 모든 페이지의 QR 이미지  → /qr/<페이지경로>.svg (각 페이지 하단에 'QR로 열기' 표시)
- data/qr_labels.yaml       → /qr-labels/ 인쇄용 라벨 페이지
- 점검 페이지는 인쇄 시 점검표 상단에 QR 자동 표시

QR 주소는 mkdocs.yml 의 site_url 기준입니다.
"""
from __future__ import annotations

import io
import re
from pathlib import Path
from urllib.parse import quote, unquote

import segno
import yaml
from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "data" / "qr_labels.yaml"
CHECKLISTS = ROOT / "data" / "checklists.yaml"


def _inspection_ids() -> dict[str, str]:
    """점검표 목록은 data/checklists.yaml 에서 읽습니다 (id → 제목)."""
    data = yaml.safe_load(CHECKLISTS.read_text(encoding="utf-8"))
    return {c["id"]: c["title"] for c in data["checklists"]}


def _page_url(site_url: str, page: str, anchor: str = "") -> str:
    """docs 경로(index.md, a/b.md)를 실제 사이트 주소로 변환 (use_directory_urls 기준)."""
    path = re.sub(r"(^|/)index\.md$", r"\1", page)
    path = re.sub(r"\.md$", "/", path)
    url = site_url.rstrip("/") + "/" + quote(path)
    if anchor:
        url += "#" + quote(anchor.strip().replace(" ", "-"))
    return url


def _svg(data: str) -> str:
    buf = io.BytesIO()
    # 오류정정 M: 스티커가 약간 오염돼도 인식, 여백(border) 2칸
    segno.make(data, error="m").save(buf, kind="svg", scale=10, border=2,
                                     dark="#000", light="#fff", xmldecl=False)
    return buf.getvalue().decode()


def _qr_uri(page: str, anchor: str = "") -> str:
    stem = re.sub(r"\.md$", "", page)
    if anchor:
        stem += "--" + re.sub(r"[^\w가-힣-]", "", anchor)
    return f"qr/{stem}.svg"


def _load_labels() -> list[dict]:
    labels = yaml.safe_load(LABELS.read_text(encoding="utf-8")).get("labels", [])
    known = {l["page"] for l in labels if not l.get("anchor")}
    for cid, name in _inspection_ids().items():  # 점검 페이지는 자동 포함
        if f"inspection/{cid}.md" not in known:
            labels.append({"label": f"{name}표" if name.endswith("점검") else f"{name} 점검표", "page": f"inspection/{cid}.md", "auto": True})
    return labels


def _labels_page(labels: list[dict], site_url: str) -> str:
    out = [
        "# QR 라벨",
        "",
        "측정소 출입문·랙·장비에 붙여 현장에서 바로 매뉴얼을 열 수 있게 하는 라벨입니다.",
        "",
        '!!! tip "인쇄 방법"',
        "    브라우저 인쇄(Ctrl+P) → 배경 그래픽 켜기 → A4로 인쇄 후 점선을 따라 자르세요. "
        "라벨 추가는 `data/qr_labels.yaml`에서 합니다.",
        "",
        '<div class="qr-grid">',
    ]
    for l in labels:
        uri = _qr_uri(l["page"], l.get("anchor", ""))
        url = _page_url(site_url, l["page"], l.get("anchor", ""))
        note = f'<div class="qr-note">{l["note"]}</div>' if l.get("note") else ""
        out.append(
            f'<div class="qr-label"><img src="../{uri}" alt="{l["label"]} QR">'
            f'<div class="qr-title">{l["label"]}</div>{note}'
            f'<div class="qr-url">{unquote(url)}</div></div>'
        )
    out += ["</div>"]
    return "\n".join(out)


def on_files(files, config):
    site_url = config.get("site_url") or "http://127.0.0.1:8000/"
    labels = _load_labels()

    # 1) 모든 문서 페이지의 QR
    pages = [f.src_uri for f in files if f.src_uri.endswith(".md")]
    targets = {(p, "") for p in pages} | {(l["page"], l.get("anchor", "")) for l in labels}
    for page, anchor in sorted(targets):
        uri = _qr_uri(page, anchor)
        if not files.get_file_from_path(uri):
            files.append(File.generated(config, uri, content=_svg(_page_url(site_url, page, anchor))))

    # 2) 인쇄용 라벨 페이지
    files.append(File.generated(config, "qr-labels.md", content=_labels_page(labels, site_url)))
    return files


def on_page_markdown(markdown, page, config, files):
    src = page.file.src_uri
    if src == "qr-labels.md":
        return markdown
    depth = src.count("/") + (0 if src.endswith("index.md") else 1)
    img = "../" * depth + _qr_uri(src)
    # 각 페이지 하단: 접어 둔 QR (모바일 공유용), 인쇄 시엔 숨김
    markdown += (
        f'\n\n<details class="qr-box"><summary>📱 QR로 이 페이지 열기</summary>'
        f'<img src="{img}" alt="이 페이지 QR" width="160"></details>\n'
    )
    # 점검표: 인쇄 머리글 옆에 QR (종이 점검표 → 온라인 매뉴얼 연결)
    if src.startswith("inspection/") and not src.endswith("index.md"):
        markdown = markdown.replace(
            '<div class="print-header" markdown>',
            f'<div class="print-header" markdown>\n<img class="print-qr" src="{img}" alt="QR">',
            1,
        )
    return markdown


def on_config(config):
    config.watch.append(str(LABELS))
    return config
