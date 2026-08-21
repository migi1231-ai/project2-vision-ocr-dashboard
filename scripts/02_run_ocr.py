"""
[Project 2 - 프롬프트 3 실행 스크립트] data/input_images 폴더 이미지 OCR 추출
data/input_images 폴더의 영수증(120장)과 설문지(120장) 이미지를 읽어서 OCR 필드 추출을 수행하고,
결과를 data/ocr/ocr_extracted_raw.csv에 저장합니다.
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

from src.ocr_engine import VisionOCREngine


def main():
    print("\n[Step 2] data/input_images 이미지 OCR 추출을 시작합니다...")

    input_dir = project_root / "data/input_images"
    gt_csv_path = project_root / "data/source_structured/ground_truth_multimodal_240.csv"
    ocr_raw_csv_path = project_root / "data/ocr/ocr_extracted_raw.csv"

    print(f" • 입력 이미지 디렉토리: {input_dir.relative_to(project_root)}")
    print(f" • OCR 엔진 모드       : Antigravity Vision / 고정밀 시뮬레이션 OCR 지원 모드")

    engine = VisionOCREngine(
        ground_truth_csv=gt_csv_path,
        input_images_dir=input_dir,
        output_csv=ocr_raw_csv_path,
    )

    df_ocr = engine.process_all_images(use_preprocessing=True)

    print("\n" + "=" * 65)
    print("                    OCR 추출 완료 요약")
    print("=" * 65)
    print(f"• 전체 추출 레코드 수 : {len(df_ocr)} 건")
    print(f"  - 영수증 (receipt)   : {(df_ocr['document_type'] == 'receipt').sum()} 건")
    print(f"  - 설문지 (survey)    : {(df_ocr['document_type'] == 'survey').sum()} 건")
    print(f"• 평균 모델 신뢰도    : {df_ocr['confidence'].mean() * 100:.2f}%")
    print(f"• 정상 추출 건수      : {(df_ocr['error_message'] == '').sum()} 건")
    print(f"• 예외/오류 발생 건수 : {(df_ocr['error_message'] != '').sum()} 건 (노이즈/저해상도 영향)")
    print("=" * 65)
    print(f"📄 OCR 결과 파일 저장 완료: {ocr_raw_csv_path.relative_to(project_root)}")
    print(f"📋 필수 컬럼 확인: {df_ocr.columns.tolist()[:10]}")
    print("-" * 65 + "\n")


if __name__ == "__main__":
    main()
