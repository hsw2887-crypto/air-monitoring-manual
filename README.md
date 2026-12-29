# 대기환경측정망 운영·점검 매뉴얼

대기환경측정망 설치·운영지침을 바탕으로 만든 측정소 운영·점검 매뉴얼 사이트입니다.
[MkDocs Material](https://squidfunk.github.io/mkdocs-material/)로 만들어져 GitHub Pages에 자동 배포됩니다.

## 폴더 구조

```
├── mkdocs.yml                  사이트 설정·메뉴
├── data/checklists.yaml        ★ 점검 항목 데이터 (여기만 수정)
├── hooks/checklists.py         YAML → 점검표 페이지·CSV 자동 생성
├── scripts/extract_guideline.py 지침 PDF → 장별 마크다운 초안
├── docs/
│   ├── guideline/              지침 요약 (장별)
│   ├── inspection/index.md     점검 개요 (각 주기 페이지는 자동 생성)
│   └── troubleshooting/        장애 대응
└── .github/workflows/deploy.yml  push 시 자동 배포
```

## 1. GitHub에 올리기

1. GitHub에서 새 저장소 생성 (예: `air-monitoring-manual`)
2. 이 폴더에서:
   ```bash
   git init && git add . && git commit -m "매뉴얼 초안"
   git branch -M main
   git remote add origin https://github.com/<아이디>/air-monitoring-manual.git
   git push -u origin main
   ```
3. 저장소 **Settings → Pages → Source** 를 **GitHub Actions** 로 선택
4. 몇 분 뒤 `https://<아이디>.github.io/air-monitoring-manual/` 에서 확인
5. 사이트 주소와 QR 주소는 배포할 때 GitHub 아이디·저장소 이름으로 **자동 설정**됩니다 (따로 고칠 필요 없음)

> 사내 자료라 외부 공개가 곤란하면 저장소를 Private으로 만드세요.
> (Private 저장소의 Pages는 유료 플랜이 필요하고, 무료라면 로컬에서만 보거나 내부 서버에 `site/` 폴더를 올리면 됩니다.)

## 2. 내 PC에서 미리보기

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve      # http://127.0.0.1:8000
```

## 3. 지침 원문 넣기

```bash
# HWP라면 한글에서 PDF로 저장한 뒤
python scripts/extract_guideline.py source/대기환경측정망_설치운영지침.pdf
```

`drafts/`에 장별 초안이 생깁니다. 원문과 대조해 `docs/guideline/`의 해당 파일로 옮기세요.

## 4. 점검 항목 수정

`data/checklists.yaml`만 수정하면 점검 페이지·인쇄용 점검표·CSV가 함께 바뀝니다.

```yaml
- check: 시료채취관 결로·누설 여부 확인
  criteria: "지침 원문의 판정기준"     # 비우면 '⚠ 원문 확인 필요' 표시
  ref: "지침 제○조"
```

새 주기(예: 반기)를 추가하려면 `checklists:`에 항목을 넣고 `mkdocs.yml`의 `nav`에 `inspection/<id>.md`를 추가합니다.

## 5. QR 코드로 조회하기

빌드할 때 QR 코드가 자동으로 만들어집니다. QR 주소는 배포 시 `https://<아이디>.github.io/<저장소이름>/`으로 자동 설정됩니다. (저장소 이름을 바꾸면 QR 주소도 바뀌니, 라벨 인쇄 전에 이름을 확정하세요.)

| 기능 | 위치 |
|---|---|
| 인쇄용 QR 라벨 (A4 한 장에 3×4) | 사이트 메뉴 **QR 라벨** |
| 모든 페이지 하단의 'QR로 이 페이지 열기' | 각 페이지 맨 아래 |
| 종이 점검표 우측 상단 QR | 점검 페이지 인쇄 시 자동 표시 |
| QR 이미지 파일 | `https://<주소>/qr/<페이지경로>.svg` |

라벨 추가는 `data/qr_labels.yaml`에서 합니다. `anchor`를 쓰면 페이지 안의 특정 절로 바로 이동합니다.

```yaml
- label: 시료채취부 점검
  page: inspection/weekly.md
  anchor: 시료채취부        # 페이지 안의 '## 시료채취부' 제목으로 이동
  note: 매니폴드 부착용
```

> 페이지 경로(파일명)를 바꾸면 이미 붙인 QR이 깨집니다. 라벨을 붙인 뒤에는 파일명을 바꾸지 마세요.
> 저장소가 Private이고 사내망에만 공개한다면, 현장 휴대폰으로 접속이 되는지 미리 확인하세요.

## 6. 협업 규칙

- 지침 개정 → **Issues → 지침 개정 반영 요청** 템플릿으로 등록
- 수정은 브랜치 → Pull Request → 검토 후 병합 (PR 단계에서 빌드 검사 자동 실행)
- 반영 후 `docs/changelog.md`에 이력 기록
