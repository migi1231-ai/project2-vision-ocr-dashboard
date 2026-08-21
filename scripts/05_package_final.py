"""
[Project 2 - 프롬프트 10 실행 스크립트] 최종 산출물 패키징 및 ZIP 압축
1. final_output 폴더 생성 및 주요 결과물 복사:
   - 정제된 OCR 데이터 Excel (ocr_cleaned_dataset.xlsx)
   - OCR 품질 리포트 (ocr_quality_report.xlsx, ocr_quality_summary.txt, data_image_validation_report.txt)
   - 대시보드 실행 파일 (vision_dashboard.py)
   - 화면 검증 리포트 (dashboard_visual_check.txt)
   - 실행 방법 README.md
2. final_output 폴더를 ZIP 파일로 압축 (project2_vision_ocr_final_package.zip)
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

project_root = Path(__file__).resolve().parent.parent


def package_artifacts():
    print("\n[Step 5] 최종 산출물 취합 및 압축 패키징을 시작합니다...")

    final_dir = project_root / "final_output"
    final_dir.mkdir(parents=True, exist_ok=True)

    # 1. 대상 파일 정의
    target_files = [
        (project_root / "data/processed/ocr_cleaned_dataset.xlsx", final_dir / "ocr_cleaned_dataset.xlsx"),
        (project_root / "reports/ocr_quality_report.xlsx", final_dir / "ocr_quality_report.xlsx"),
        (project_root / "reports/ocr_quality_summary.txt", final_dir / "ocr_quality_summary.txt"),
        (project_root / "reports/data_image_validation_report.txt", final_dir / "data_image_validation_report.txt"),
        (project_root / "reports/dashboard_visual_check.txt", final_dir / "dashboard_visual_check.txt"),
        (project_root / "app/vision_dashboard.py", final_dir / "vision_dashboard.py"),
        (project_root / "index.html", final_dir / "index.html"),
        (project_root / "data/processed/ocr_cleaned_dataset.json", final_dir / "ocr_cleaned_dataset.json"),
        (project_root / "README.md", final_dir / "README.md"),
    ]

    copied_count = 0
    for src, dst in target_files:
        if src.exists():
            shutil.copy2(src, dst)
            copied_count += 1
            print(f" -> [복사] {src.relative_to(project_root)} -> final_output/{dst.name}")
        else:
            print(f" -> [주의] 원본 파일이 아직 생성되지 않음: {src.name}")

    # 2. ZIP 압축 파일 생성
    zip_path = project_root / "final_output/project2_vision_ocr_final_package.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in final_dir.glob("*.*"):
            if file.name != zip_path.name:
                zipf.write(file, arcname=file.name)

    print("\n" + "=" * 60)
    print("               최종 산출물 패키징 완료")
    print("=" * 60)
    print(f"• 취합된 결과물 파일 수: {copied_count} 개")
    print(f"• 최종 산출물 폴더    : final_output/")
    print(f"• 최종 압축 ZIP 파일  : final_output/{zip_path.name}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    package_artifacts()
