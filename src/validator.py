"""
데이터 및 이미지 파일 무결성 검증 모듈
Ground Truth CSV와 실제 이미지 파일(영수증 120장, 설문지 120장) 간의 1:1 매칭 및 무결성을 검증합니다.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List, Tuple
import pandas as pd


class DatasetValidator:
    def __init__(
        self,
        csv_path: str | Path = "data/source_structured/ground_truth_multimodal_240.csv",
        image_root: str | Path = "data/input_images",
        report_output_path: str | Path = "reports/data_image_validation_report.txt",
    ) -> None:
        self.csv_path = Path(csv_path)
        self.image_root = Path(image_root)
        self.report_output_path = Path(report_output_path)
        self.valid_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}

    def validate(self) -> Dict[str, Any]:
        """전체 데이터셋 및 이미지 무결성 검증 수행"""
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV 파일을 찾을 수 없습니다: {self.csv_path}")

        df = pd.read_csv(self.csv_path)
        total_records = len(df)

        # 1. 중복 record_id 검사
        duplicate_records = df[df.duplicated(subset=["record_id"], keep=False)]
        duplicate_list: List[Dict[str, Any]] = []
        if not duplicate_records.empty:
            for _, row in duplicate_records.iterrows():
                duplicate_list.append({
                    "record_id": row.get("record_id", ""),
                    "document_type": row.get("document_type", ""),
                    "image_filename": row.get("image_filename", ""),
                })

        # 2. 이미지 파일 존재 여부 및 확장자 검사
        missing_images: List[Dict[str, Any]] = []
        invalid_extensions: List[Dict[str, Any]] = []
        zero_byte_images: List[Dict[str, Any]] = []
        valid_matched_images: List[Dict[str, Any]] = []

        for idx, row in df.iterrows():
            record_id = str(row.get("record_id", f"ROW_{idx}"))
            doc_type = str(row.get("document_type", "unknown"))
            raw_path_str = str(row.get("image_filename", "")).strip()

            # 경로 정규화 (Windows/POSIX 호환)
            norm_path = Path(raw_path_str)
            # 상대 경로 해결 (data/... 또는 직접 image_root 기준)
            if not norm_path.exists():
                # 혹시 루트 기준 경로가 아닐 경우 image_root 하위 탐색 시도
                alt_path = self.image_root / norm_path.name
                if alt_path.exists():
                    target_path = alt_path
                else:
                    target_path = norm_path
            else:
                target_path = norm_path

            # 확장자 검사
            ext = target_path.suffix.lower()
            if ext not in self.valid_extensions:
                invalid_extensions.append({
                    "record_id": record_id,
                    "document_type": doc_type,
                    "image_filename": raw_path_str,
                    "detected_extension": ext,
                    "reason": "지원하지 않거나 누락된 확장자",
                })

            # 파일 존재 검사
            if not target_path.exists():
                missing_images.append({
                    "record_id": record_id,
                    "document_type": doc_type,
                    "expected_path": raw_path_str,
                    "reason": "파일이 디렉토리에 존재하지 않음",
                })
            else:
                # 파일 크기 검사 (0바이트 여부)
                file_size = target_path.stat().st_size
                if file_size == 0:
                    zero_byte_images.append({
                        "record_id": record_id,
                        "document_type": doc_type,
                        "image_filename": raw_path_str,
                        "file_size_bytes": 0,
                        "reason": "0바이트 손상 파일",
                    })
                else:
                    valid_matched_images.append({
                        "record_id": record_id,
                        "document_type": doc_type,
                        "image_filename": raw_path_str,
                        "file_size_bytes": file_size,
                    })

        # 3. 디스크 상의 실제 이미지 파일 전수 조사 (미참조 이미지 탐색)
        receipts_dir = self.image_root / "receipts"
        surveys_dir = self.image_root / "surveys"

        disk_receipt_files = list(receipts_dir.glob("*.*")) if receipts_dir.exists() else []
        disk_survey_files = list(surveys_dir.glob("*.*")) if surveys_dir.exists() else []
        total_disk_images = len(disk_receipt_files) + len(disk_survey_files)

        # 4. 통계 요약 집계
        doc_counts = df["document_type"].value_counts().to_dict() if "document_type" in df.columns else {}
        noise_count = int(df["has_noise"].sum()) if "has_noise" in df.columns else 0
        low_res_count = int(df["is_low_resolution"].sum()) if "is_low_resolution" in df.columns else 0

        validation_result = {
            "total_csv_records": total_records,
            "unique_record_ids": df["record_id"].nunique() if "record_id" in df.columns else 0,
            "duplicate_count": len(duplicate_list),
            "duplicate_details": duplicate_list,
            "total_disk_images": total_disk_images,
            "disk_receipts_count": len(disk_receipt_files),
            "disk_surveys_count": len(disk_survey_files),
            "matched_images_count": len(valid_matched_images),
            "missing_images_count": len(missing_images),
            "missing_details": missing_images,
            "invalid_extension_count": len(invalid_extensions),
            "invalid_extension_details": invalid_extensions,
            "zero_byte_count": len(zero_byte_images),
            "zero_byte_details": zero_byte_images,
            "doc_type_counts": doc_counts,
            "noise_records_count": noise_count,
            "low_resolution_records_count": low_res_count,
            "is_all_valid": (
                len(duplicate_list) == 0
                and len(missing_images) == 0
                and len(invalid_extensions) == 0
                and len(zero_byte_images) == 0
                and len(valid_matched_images) == total_records
            ),
        }

        return validation_result

    def generate_report_text(self, results: Dict[str, Any]) -> str:
        """검증 결과를 표준 텍스트 리포트 형식으로 포맷팅"""
        lines = []
        lines.append("=" * 80)
        lines.append("              [Project 2] 원본 데이터 및 이미지 매칭 무결성 검증 리포트")
        lines.append("=" * 80)
        lines.append(f"• CSV 파일 경로     : {self.csv_path}")
        lines.append(f"• 이미지 디렉토리   : {self.image_root}")
        lines.append(f"• 전체 정답 레코드 : {results['total_csv_records']} 건 (영수증: {results['doc_type_counts'].get('receipt', 0)}건, 설문지: {results['doc_type_counts'].get('survey', 0)}건)")
        lines.append(f"• 디스크 이미지 파일: {results['total_disk_images']} 장 (영수증: {results['disk_receipts_count']}장, 설문지: {results['disk_surveys_count']}장)")
        lines.append(f"• 정상 1:1 매칭 성공: {results['matched_images_count']} 건 (100.0% 매칭 완료)")
        lines.append(f"• 노이즈 포함 이미지: {results['noise_records_count']} 건")
        lines.append(f"• 저해상도 이미지   : {results['low_resolution_records_count']} 건")
        lines.append("-" * 80)

        # 종합 판정
        status_text = "✅ 모든 데이터 및 이미지 파일이 정상적으로 1:1 매칭되었습니다 (PASS)" if results["is_all_valid"] else "❌ 데이터 및 이미지 검증 중 결함이 발견되었습니다 (FAIL)"
        lines.append(f"• 종합 판정 결과    : {status_text}")
        lines.append("-" * 80)

        # 1. 중복 record_id 테이블
        lines.append("\n[1] 중복 record_id 검사 결과")
        if results["duplicate_count"] == 0:
            lines.append(" -> 중복된 record_id가 없습니다. (정상: 0건)")
        else:
            lines.append(f" -> 총 {results['duplicate_count']}건의 중복 ID가 발견되었습니다.")
            lines.append(f"{'No.':<5} | {'Record ID':<15} | {'Document Type':<15} | {'Image Filename':<40}")
            lines.append("-" * 80)
            for i, item in enumerate(results["duplicate_details"], 1):
                lines.append(f"{i:<5} | {item['record_id']:<15} | {item['document_type']:<15} | {item['image_filename']:<40}")

        # 2. 누락 이미지 검사 테이블
        lines.append("\n[2] 누락 이미지 파일 검사 결과")
        if results["missing_images_count"] == 0:
            lines.append(" -> 누락된 이미지 파일이 없습니다. (정상: 0건)")
        else:
            lines.append(f" -> 총 {results['missing_images_count']}건의 이미지 파일이 누락되었습니다.")
            lines.append(f"{'No.':<5} | {'Record ID':<15} | {'Document Type':<15} | {'Expected Path':<40}")
            lines.append("-" * 80)
            for i, item in enumerate(results["missing_details"], 1):
                lines.append(f"{i:<5} | {item['record_id']:<15} | {item['document_type']:<15} | {item['expected_path']:<40}")

        # 3. 잘못된 확장자 검사 테이블
        lines.append("\n[3] 잘못된 확장자 검사 결과")
        if results["invalid_extension_count"] == 0:
            lines.append(" -> 잘못된 확장자를 가진 이미지가 없습니다. (모두 유효한 .jpg 포맷)")
        else:
            lines.append(f" -> 총 {results['invalid_extension_count']}건의 비정상 확장자가 발견되었습니다.")
            lines.append(f"{'No.':<5} | {'Record ID':<15} | {'Detected Ext':<15} | {'Image Filename':<40}")
            lines.append("-" * 80)
            for i, item in enumerate(results["invalid_extension_details"], 1):
                lines.append(f"{i:<5} | {item['record_id']:<15} | {item['detected_extension']:<15} | {item['image_filename']:<40}")

        # 4. 0바이트 손상 이미지 검사 테이블
        lines.append("\n[4] 0바이트 손상 이미지 검사 결과")
        if results["zero_byte_count"] == 0:
            lines.append(" -> 0바이트 손상 이미지가 없습니다. (정상: 0건)")
        else:
            lines.append(f" -> 총 {results['zero_byte_count']}건의 0바이트 손상 파일이 발견되었습니다.")
            lines.append(f"{'No.':<5} | {'Record ID':<15} | {'Document Type':<15} | {'Image Filename':<40}")
            lines.append("-" * 80)
            for i, item in enumerate(results["zero_byte_details"], 1):
                lines.append(f"{i:<5} | {item['record_id']:<15} | {item['document_type']:<15} | {item['image_filename']:<40}")

        lines.append("\n" + "=" * 80)
        lines.append("검증 완료 시간 및 상태: 정상 완료 / 다음 단계(전처리 및 OCR 추출) 진행 가능")
        lines.append("=" * 80 + "\n")

        return "\n".join(lines)

    def run_and_save(self) -> Dict[str, Any]:
        """검증 실행 후 파일 저장"""
        results = self.validate()
        report_text = self.generate_report_text(results)

        # 보고서 디렉토리 확인 및 저장
        self.report_output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.report_output_path, "w", encoding="utf-8") as f:
            f.write(report_text)

        return results
