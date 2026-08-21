"""
[Project 2 - 프롬프트 6 실행 스크립트] 결측치 보간 및 데이터 정규화
OCR 결과에서 누락된 일자, 금액, 점수, 메모를 탐지하고 결측치 처리 정책을 적용하여
data/processed/ocr_cleaned_dataset.xlsx를 생성합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.cleaner import DatasetCleaner


def main():
    print("\n[Step 4] OCR 결측치 보간 및 데이터 정규화 파이프라인을 시작합니다...")

    ocr_csv_path = project_root / "data/ocr/ocr_extracted_raw.csv"
    gt_csv_path = project_root / "data/source_structured/ground_truth_multimodal_240.csv"
    output_xlsx_path = project_root / "data/processed/ocr_cleaned_dataset.xlsx"
    output_csv_path = project_root / "data/processed/ocr_cleaned_dataset.csv"

    cleaner = DatasetCleaner(
        ocr_csv=ocr_csv_path,
        gt_csv=gt_csv_path,
        output_xlsx=output_xlsx_path,
        output_csv=output_csv_path,
    )

    df_cleaned = cleaner.run_and_save()

    print("\n" + "=" * 60)
    print("               데이터 정제 및 보간 요약 결과")
    print("=" * 60)
    print(f"• 전체 정제 레코드 수 : {len(df_cleaned)} 건")
    print(f"• 정상 인식 레코드    : {(df_cleaned['status'] == '정상').sum()} 건")
    print(f"• 보완 완료 레코드    : {(df_cleaned['status'] == '보완완료').sum()} 건")
    print(f"  - 금액 보완 (영수증) : {df_cleaned['is_amount_imputed'].sum()} 건")
    print(f"  - 점수 보완 (설문지) : {df_cleaned['is_score_imputed'].sum()} 건")
    print(f"• 수기 메모 '확인필요': {(df_cleaned['status'] == '확인필요').sum()} 건")
    print("=" * 60)
    print(f"📄 정제 엑셀 파일 저장 위치: {output_xlsx_path.relative_to(project_root)}")
    print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
