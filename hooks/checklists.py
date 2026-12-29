"""MkDocs hook: data/checklists.yaml 을 읽어 점검표 페이지와 CSV를 빌드 시 생성합니다.

생성된 파일은 docs/ 폴더에 쓰지 않고 메모리에서만 추가하므로
`mkdocs serve` 중 무한 재빌드가 생기지 않습니다.
"""
from __future__ import annotations

import csv
import io
from pathlib import Path

import yaml
from mkdocs.structure.files import File

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "checklists.yaml"
MISSING = "⚠ 원문 확인 필요"


def _esc(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ")


def load() -> list[dict]:
    with DATA.open(encoding="utf-8") as f:
        return yaml.safe_load(f)["checklists"]


def render_markdown(cl: dict) -> str:
    total = sum(len(s["items"]) for s in cl["sections"])
    missing = sum(
        1 for s in cl["sections"] for it in s["items"] if not it.get("criteria")
    )
    lines = [
        f"# {cl['title']}",
        "",
        f"**점검 주기:** {cl['cycle']} · **항목 수:** {total}",
        "",
        cl.get("summary", ""),
        "",
    ]
    if missing:
        lines += [
            '!!! warning "판정기준 미입력"',
            f"    {missing}개 항목의 판정기준이 비어 있습니다. "
            "`data/checklists.yaml`에 지침 원문 기준을 입력하세요.",
            "",
        ]
    lines += [
        f"[:material-download: CSV 점검표 내려받기](../checklists/{cl['id']}.csv){{ .md-button }}"
        " [:material-printer: 인쇄](javascript:window.print()){ .md-button }",
        "",
        '<div class="print-header" markdown>',
        "",
        "| 측정소명 | 점검일 | 점검자 | 확인자 |",
        "|---|---|---|---|",
        "| | | | |",
        "",
        "</div>",
        "",
    ]
    no = 0
    for sec in cl["sections"]:
        lines += [f"## {sec['name']}", "", "| No | 점검 항목 | 판정기준 | 근거 | 결과 | 비고 |",
                  "|:--:|---|---|---|:--:|---|"]
        for it in sec["items"]:
            no += 1
            lines.append(
                f"| {no} | {_esc(it['check'])} | {_esc(it.get('criteria')) or MISSING} "
                f"| {_esc(it.get('ref')) or '-'} | ☐적합 ☐부적합 | |"
            )
        lines.append("")
    lines += ["## 특이사항", "", "&nbsp;", "", "---",
              "*이 페이지는 `data/checklists.yaml`에서 자동 생성됩니다. 직접 수정하지 마세요.*"]
    return "\n".join(lines)


def render_csv(cl: dict) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["No", "구분", "점검항목", "판정기준", "근거", "결과", "비고"])
    no = 0
    for sec in cl["sections"]:
        for it in sec["items"]:
            no += 1
            w.writerow([no, sec["name"], it["check"], it.get("criteria") or "",
                        it.get("ref") or "", "", ""])
    return "\ufeff" + buf.getvalue()  # 엑셀 한글 깨짐 방지용 BOM


def on_files(files, config):
    for cl in load():
        for uri, content in (
            (f"inspection/{cl['id']}.md", render_markdown(cl)),
            (f"checklists/{cl['id']}.csv", render_csv(cl)),
        ):
            old = files.get_file_from_path(uri)
            if old:
                files.remove(old)
            files.append(File.generated(config, uri, content=content))
    return files


def on_config(config):
    # YAML이 바뀌면 serve 중에도 자동 재빌드
    config.watch.append(str(DATA))
    return config
