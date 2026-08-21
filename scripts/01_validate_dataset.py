"""
[Project 2 - 프롬프트 2 실행 스크립트] 원본 데이터와 이미지 매칭 검증
CSV의 image_filename 컬럼을 기준으로 실제 이미지 파일(영수증 120장, 설문지 120장)이 모두 존재하는지 검사하고,
reports/data_image_validation_report.txt를 생성합니다.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Windows 콘솔 UTF-8 인코딩 보장
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

# 프로젝트 루트 디렉토리를 sys.path에 추가
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.validator import DatasetValidator



def main():
    print("\n[Step 1] 원본 데이터 및 이미지 매칭 무결성 검증을 시작합니다...")
    
    csv_path = project_root / "data/source_structured/ground_truth_multimodal_240.csv"
    image_root = project_root / "data/input_images"
    report_path = project_root / "reports/data_image_validation_report.txt"

    validator = DatasetValidator(
        csv_path=csv_path,
        image_root=image_root,
        report_output_path=report_path,
    )

    results = validator.run_and_save()

    print("\n" + "=" * 60)
    print("                 검증 요약 결과")
    print("=" * 60)
    print(f"• 전체 정답 레코드 수   : {results['total_csv_records']} 건")
    print(f"  - 영수증(receipt)      : {results['doc_type_counts'].get('receipt', 0)} 건")
    print(f"  - 설문지(survey)       : {results['doc_type_counts'].get('survey', 0)} 건")
    print(f"• 디스크 이미지 파일 수 : {results['total_disk_images']} 장")
    print(f"• 1:1 매칭 성공 건수    : {results['matched_images_count']} 건")
    print(f"• 중복 record_id 건수   : {results['duplicate_count']} 건")
    print(f"• 누락된 이미지 건수    : {results['missing_images_count']} 건")
    print(f"• 비정상 확장자 건수    : {results['invalid_extension_count']} 건")
    print(f"• 0바이트 손상 파일     : {results['zero_byte_count']} 건")
    print("=" * 60)
    
    if results["is_all_valid"]:
        print("✅ 검증 성공: 240건 모든 데이터와 이미지가 정상 1:1 매칭되었습니다.")
    else:
        print("⚠️ 검증 결함 발견: 상세 내용은 생성된 보고서를 확인하세요.")
        
    print(f"📄 검증 리포트 저장 위치: {report_path.relative_to(project_root)}")
    print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
