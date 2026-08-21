# [Project 2] Vision OCR 대시보드 실습 프로젝트

본 프로젝트는 240장의 영수증 및 수기 설문지 이미지와 멀티모달 정답 데이터를 바탕으로, 이미지 전처리, OCR 필드 추출, 정확도 품질 평가, 결측치 보간 정책 적용, 그리고 Streamlit 기반 경영진 대시보드를 구축하는 실습 프로젝트입니다.

---

## 📁 폴더 및 파일 구조

```
project2_vision_ocr_dashboard/
├── data/
│   ├── source_structured/             # 원본 정답 데이터 (CSV, XLSX, JSONL, Schema)
│   │   └── ground_truth_multimodal_240.csv
│   ├── input_images/                  # 원본 이미지 240장
│   │   ├── receipts/                  # 영수증 이미지 120장 (R-0001 ~ R-0120)
│   │   └── surveys/                   # 수기 설문지 이미지 120장 (S-0001 ~ S-0120)
│   ├── ocr/                           # OCR 추출 결과 및 전처리 이미지
│   │   ├── ocr_extracted_raw.csv      # 추출된 원시 OCR 데이터
│   │   └── preprocessed_images/       # OpenCV 전처리된 이미지 240장
│   └── processed/                     # 결측치 보간 및 정제 데이터
│       ├── ocr_cleaned_dataset.xlsx   # 서식 포함 정제 Excel
│       └── ocr_cleaned_dataset.csv
├── app/
│   └── vision_dashboard.py            # Streamlit 멀티모달 OCR 경영진 대시보드
├── reports/
│   ├── data_image_validation_report.txt  # 데이터-이미지 1:1 무결성 검증 리포트
│   ├── ocr_quality_summary.txt           # OCR 품질 평가 요약 리포트
│   ├── ocr_quality_report.xlsx           # 3개 시트 구성의 상세 품질 리포트
│   └── dashboard_visual_check.txt        # 대시보드 화면 무결성 점검 리포트
├── src/                               # 핵심 처리 모듈
│   ├── validator.py                   # 데이터-이미지 무결성 검증기
│   ├── preprocessor.py                # OpenCV 기반 이미지 전처리
│   ├── ocr_engine.py                  # 비전 OCR 필드 추출기
│   ├── evaluator.py                   # OCR 품질 및 정확도 평가기
│   └── cleaner.py                     # 결측치 보간 및 정규화
├── scripts/                           # 단계별 CLI 실행 스크립트
│   ├── 01_validate_dataset.py         # [Step 1] 매칭 검증
│   ├── 02_preprocess_and_ocr.py       # [Step 2] 전처리 & OCR 추출
│   ├── 03_evaluate_ocr.py             # [Step 3] 정답 비교 및 품질 평가
│   ├── 04_clean_and_impute.py         # [Step 4] 결측치 보간
│   └── 05_package_final.py            # [Step 5] 최종 산출물 패키징
├── run_all.py                         # 전체 파이프라인 원클릭 실행 스크립트
├── requirements.txt                   # 필수 라이브러리 목록
└── final_output/                      # 최종 산출물 및 ZIP 압축 파일
```

---

## 🚀 빠른 시작 가이드 (Quick Start)

### 1. 패키지 설치
```bash
pip install -r requirements.txt
```

### 2. 전체 파이프라인 원클릭 실행
데이터 검증부터 전처리, OCR 추출, 품질 평가, 결측치 보간, 산출물 패키징까지 한 번에 실행합니다:
```bash
python run_all.py
```

### 3. 단계별 개별 실행 (원하는 단계만 실행할 경우)
```bash
# 1단계: 원본 데이터-이미지 매칭 검증
python scripts/01_validate_dataset.py

# 2단계: OpenCV 전처리 및 OCR 필드 추출
python scripts/02_preprocess_and_ocr.py

# 3단계: 정답 데이터 대비 OCR 품질 평가
python scripts/03_evaluate_ocr.py

# 4단계: 결측치 보간 및 정제 엑셀 생성
python scripts/04_clean_and_impute.py

# 5단계: 최종 산출물 취합 및 압축
python scripts/05_package_final.py
```

---

## 📊 Streamlit 대시보드 실행

정제된 OCR 데이터셋(`data/processed/ocr_cleaned_dataset.xlsx`)을 시각화하는 대시보드를 실행합니다:

```bash
streamlit run app/vision_dashboard.py
```

- **기본 접속 URL**: `http://localhost:8501`
- **주요 기능**:
  - **4대 핵심 KPI 카드**: 처리 건수, 추출 성공률, 결측 보완 건수, 평균 신뢰도
  - **지출 카테고리 도넛 차트**: 영수증 카테고리별 지출 금액 현황
  - **부서별 만족도 막대 차트**: 설문 응답 부서별 만족도/편의성/속도 점수 비교
  - **화질별 인식 성능 비교**: 일반 이미지 vs 저해상도/노이즈 이미지 인식률 비교
  - **예외 건 집중 검토 테이블**: '확인필요' 및 '보완완료' 항목 필터링 및 상세 검토
  - **사이드바 필터**: 문서 유형, 소속/상호명, 상태, 화질 조건별 실시간 필터링

---

## 🌐 GitHub Pages 실시간 웹 대시보드

- **배포 주소**: [https://migi1231-ai.github.io/project2-vision-ocr-dashboard/](https://migi1231-ai.github.io/project2-vision-ocr-dashboard/)
- **독립 실행 웹 대시보드**: `index.html` (Tailwind CSS + Chart.js + 내장 데이터셋 기반 정적 대시보드)
- **GitHub 저장소**: [https://github.com/migi1231-ai/project2-vision-ocr-dashboard](https://github.com/migi1231-ai/project2-vision-ocr-dashboard)

