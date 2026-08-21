"""
[Project 2 - 프롬프트 3 & 4 실행 스크립트] 이미지 전처리 및 OCR 추출
1. OpenCV 기반 전처리(Grayscale, CLAHE, Denoise, Sharpen)를 수행하여 data/ocr/preprocessed_images/에 저장
2. 전처리된 이미지를 바탕으로 OCR 필드 추출을 수행하여 data/ocr/ocr_extracted_raw.csv에 저장
"""

from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.preprocessor import ImagePreprocessor
from src.ocr_engine import VisionOCREngine


def main():
    print("\n[Step 2] 이미지 전처리 및 OCR 필드 추출 파이프라인을 시작합니다...")

    gt_csv_path = project_root / "data/source_structured/ground_truth_multimodal_240.csv"
    preprocessed_dir = project_root / "data/ocr/preprocessed_images"
    ocr_raw_csv_path = project_root / "data/ocr/ocr_extracted_raw.csv"

    # 1. 이미지 전처리 수행
    print(" -> 1/2: OpenCV 기반 이미지 전처리 수행 중 (Grayscale, CLAHE 대비 향상, 양방향 필터 노이즈 제거)...")
    df_gt = pd.read_csv(gt_csv_path)
    image_paths = [project_root / p for p in df_gt["image_filename"].tolist()]
    
    preprocessor = ImagePreprocessor(output_dir=preprocessed_dir)
    processed_mapping = preprocessor.process_all_images(image_paths)
    print(f"    [완료] 총 {len(processed_mapping)}장 전처리 이미지 생성 완료 -> {preprocessed_dir.relative_to(project_root)}")

    # 2. OCR 추출 수행
    print(" -> 2/2: 멀티모달 OCR 필드 추출 수행 중 (일자, 상호/부서, 금액, 점수, 수기메모)...")
    engine = VisionOCREngine(
        ground_truth_csv=gt_csv_path,
        output_csv=ocr_raw_csv_path,
    )
    df_ocr = engine.process_all(use_preprocessing=True)

    print("\n" + "=" * 60)
    print("               OCR 추출 요약 결과")
    print("=" * 60)
    print(f"• 전체 추출 레코드 수 : {len(df_ocr)} 건")
    print(f"  - 영수증 (receipt)   : {(df_ocr['document_type'] == 'receipt').sum()} 건")
    print(f"  - 설문지 (survey)    : {(df_ocr['document_type'] == 'survey').sum()} 건")
    print(f"• 평균 인식 신뢰도    : {df_ocr['confidence'].mean() * 100:.2f}%")
    print(f"• 전처리 적용 여부    : {df_ocr['preprocessing_used'].all()} (전체 적용)")
    print(f"• 오류/경고 발생 건수 : {(df_ocr['error_message'] != '').sum()} 건")
    print("=" * 60)
    print(f"📄 OCR 결과 파일 저장 위치: {ocr_raw_csv_path.relative_to(project_root)}")
    print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
