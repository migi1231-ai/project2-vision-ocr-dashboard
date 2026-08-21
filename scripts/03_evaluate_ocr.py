"""
[Project 2 - 프롬프트 5 실행 스크립트] OCR 결과와 정답 데이터 비교 및 품질 리포트 생성
data/ocr/ocr_extracted_raw.csv와 data/source_structured/ground_truth_multimodal_240.csv를 비교하여
reports/ocr_quality_summary.txt 및 reports/ocr_quality_report.xlsx를 생성합니다.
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

from src.evaluator import OCRQualityEvaluator


def main():
    print("\n[Step 3] OCR 추출 결과와 Ground Truth 정답 데이터 품질 평가를 시작합니다...")

    ocr_csv_path = project_root / "data/ocr/ocr_extracted_raw.csv"
    gt_csv_path = project_root / "data/source_structured/ground_truth_multimodal_240.csv"
    report_txt_path = project_root / "reports/ocr_quality_summary.txt"
    report_xlsx_path = project_root / "reports/ocr_quality_report.xlsx"

    evaluator = OCRQualityEvaluator(
        ocr_csv=ocr_csv_path,
        gt_csv=gt_csv_path,
        report_txt=report_txt_path,
        report_xlsx=report_xlsx_path,
    )

    summary = evaluator.run_and_save()

    print("\n" + "=" * 60)
    print("               OCR 품질 평가 요약 결과")
    print("=" * 60)
    print(f"• 전체 비교 대상 문서 수 : {summary['total_count']} 건")
    print(f"• 영수증 상호명 정확도   : {summary['receipt_store_accuracy']:.2f}%")
    print(f"• 영수증 합계금액 정확도 : {summary['receipt_amount_accuracy']:.2f}%")
    print(f"• 설문지 응답부서 정확도 : {summary['survey_dept_accuracy']:.2f}%")
    print(f"• 설문지 설문점수 정확도 : {summary['survey_score_accuracy']:.2f}%")
    print(f"• 수기 메모 추출 성공률  : {summary['note_success_rate']:.2f}%")
    print(f"• 일반 이미지 인식 성공률: {summary['clean_success_rate']:.2f}%")
    print(f"• 저해상도 이미지 성공률 : {summary['lowres_success_rate']:.2f}%")
    print(f"• 결측/오류 발생 건수    : {summary['total_errors']} 건")
    print("=" * 60)
    print(f"📄 요약 리포트 저장 위치 : {report_txt_path.relative_to(project_root)}")
    print(f"📊 엑셀 리포트 저장 위치 : {report_xlsx_path.relative_to(project_root)}")
    print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
