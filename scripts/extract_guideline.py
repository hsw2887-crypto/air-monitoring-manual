"""지침 원문 PDF에서 텍스트를 뽑아 장(章)별 마크다운 초안으로 나눕니다.

사용법:
    python scripts/extract_guideline.py source/지침.pdf
    python scripts/extract_guideline.py source/지침.pdf --out drafts

HWP 원문은 한글 프로그램에서 [다른 이름으로 저장 → PDF] 후 사용하세요.
결과물은 초안입니다. 표·그림은 깨질 수 있으니 원문과 대조해 docs/guideline/ 에 옮기세요.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import pdfplumber

CHAPTER = re.compile(r"^\s*제\s*(\d+)\s*장\s*(.*)$")
ARTICLE = re.compile(r"^\s*(제\s*\d+\s*조(?:의\s*\d+)?)\s*(\(.+?\))?")
ITEM = re.compile(r"^\s*(\d+)\.\s+")


def extract_text(pdf_path: Path) -> list[str]:
    lines: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for line in text.splitlines():
                line = line.rstrip()
                # 쪽번호만 있는 줄 제거 (예: "- 12 -")
                if re.fullmatch(r"\s*-?\s*\d+\s*-?\s*", line):
                    continue
                lines.append(line)
    return lines


def to_markdown(line: str) -> str:
    if m := ARTICLE.match(line):
        return f"\n### {m.group(0).strip()}\n\n{line[m.end():].strip()}"
    if ITEM.match(line):
        return line.strip()
    return line


def split_chapters(lines: list[str]) -> list[tuple[str, str, list[str]]]:
    chapters: list[tuple[str, str, list[str]]] = []
    cur_no, cur_title, buf = "00", "머리말", []
    for line in lines:
        if m := CHAPTER.match(line):
            if buf:
                chapters.append((cur_no, cur_title, buf))
            cur_no, cur_title, buf = f"{int(m.group(1)):02d}", m.group(2).strip(), []
        else:
            buf.append(to_markdown(line))
    if buf:
        chapters.append((cur_no, cur_title, buf))
    return chapters


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--out", type=Path, default=Path("drafts"))
    args = ap.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    chapters = split_chapters(extract_text(args.pdf))
    for no, title, body in chapters:
        path = args.out / f"{no}-draft.md"
        header = f"# 제{int(no)}장 {title}\n\n" if no != "00" else f"# {title}\n\n"
        path.write_text(header + "\n".join(body).strip() + "\n", encoding="utf-8")
        print(f"✔ {path}  ({len(body)}줄)")
    print(f"\n총 {len(chapters)}개 파일을 {args.out}/ 에 만들었습니다.")


if __name__ == "__main__":
    main()
