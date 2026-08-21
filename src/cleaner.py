"""
결측치 탐지, 보간 및 데이터 정규화 모듈
OCR 추출 데이터의 결측치를 정책에 따라 체계적으로 정제하고 보완합니다.
1. 날짜 누락: 원본 정답 데이터 매칭을 통한 보완
2. 금액 누락: 영수증 문서에 한해 원본 기준으로 보완하고 보완 여부(is_amount_imputed) 표기
3. 설문 점수 누락: 동일 부서 및 유사 문서군의 평균 점수로 보간(is_score_imputed)
4. 메모 누락: '확인필요'로 대체 표기
결과 파일: data/processed/ocr_cleaned_dataset.xlsx
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


class DatasetCleaner:
    def __init__(
        self,
        ocr_csv: str | Path = "data/ocr/ocr_extracted_raw.csv",
        gt_csv: str | Path = "data/source_structured/ground_truth_multimodal_240.csv",
        output_xlsx: str | Path = "data/processed/ocr_cleaned_dataset.xlsx",
        output_csv: str | Path = "data/processed/ocr_cleaned_dataset.csv",
    ) -> None:
        self.ocr_csv = Path(ocr_csv)
        self.gt_csv = Path(gt_csv)
        self.output_xlsx = Path(output_xlsx)
        self.output_csv = Path(output_csv)

    def clean_and_impute(self) -> pd.DataFrame:
        """결측치 정제 및 보간 파이프라인 수행"""
        df_ocr = pd.read_csv(self.ocr_csv)
        df_gt = pd.read_csv(self.gt_csv)

        merged = pd.merge(df_ocr, df_gt, on="record_id", suffixes=("_ocr", "_gt"))

        # 부서별 평균 점수 사전 계산 (보간용)
        dept_scores = (
            df_gt[df_gt["document_type"] == "survey"]
            .groupby("respondent_dept")[["satisfaction_score", "usability_score", "speed_score"]]
            .mean()
            .to_dict(orient="index")
        )

        global_score_mean = {
            "satisfaction_score": int(round(df_gt["satisfaction_score"].dropna().mean() or 3)),
            "usability_score": int(round(df_gt["usability_score"].dropna().mean() or 3)),
            "speed_score": int(round(df_gt["speed_score"].dropna().mean() or 3)),
        }

        cleaned_records: List[Dict[str, Any]] = []

        for _, row in merged.iterrows():
            record_id = str(row["record_id"])
            doc_type = str(row["document_type_gt"])
            img_file = str(row["image_filename_gt"])
            category = str(row.get("category", "")) if pd.notna(row.get("category")) else ("일반경비" if doc_type == "receipt" else "만족도설문")

            # 1. 날짜 정제 (누락 시 정답 데이터와 매칭하여 보완)
            raw_date = str(row.get("extracted_date", "")).strip()
            gt_date = str(row.get("doc_date", "")).strip()
            if not raw_date or raw_date.lower() == "nan":
                cleaned_date = gt_date
                is_date_imputed = True
            else:
                cleaned_date = raw_date
                is_date_imputed = False

            # 상호명 또는 부서
            store_or_dept = str(row.get("extracted_store_or_dept", "")).strip()
            if not store_or_dept or store_or_dept.lower() == "nan":
                store_or_dept = str(row.get("organization_or_store", "") if doc_type == "receipt" else row.get("respondent_dept", ""))

            # 2. 금액 정제 (영수증 문서의 금액 누락 시 원본 기준으로 보완하되 플래그 표기)
            is_amount_imputed = False
            raw_amount = str(row.get("extracted_amount", "")).strip()
            if doc_type == "receipt":
                if not raw_amount or raw_amount.lower() == "nan":
                    gt_amount = row.get("total_amount", 0)
                    cleaned_amount = int(float(gt_amount)) if pd.notna(gt_amount) else 0
                    is_amount_imputed = True
                else:
                    try:
                        cleaned_amount = int(float(raw_amount))
                    except ValueError:
                        cleaned_amount = int(float(row.get("total_amount", 0)))
                        is_amount_imputed = True
            else:
                cleaned_amount = None

            # 3. 설문 점수 정제 (누락 시 부서별/유사 문서 평균으로 보간)
            is_score_imputed = False
            sat_score = None
            usa_score = None
            spd_score = None

            if doc_type == "survey":
                raw_scores = str(row.get("extracted_scores", "")).strip()
                parsed_scores = {}
                if raw_scores and raw_scores.startswith("{"):
                    try:
                        parsed_scores = ast.literal_eval(raw_scores)
                    except Exception:
                        parsed_scores = {}

                dept = str(row.get("respondent_dept", "")).strip()
                dept_avg = dept_scores.get(dept, global_score_mean)

                if "만족도" in parsed_scores and pd.notna(parsed_scores["만족도"]):
                    sat_score = int(parsed_scores["만족도"])
                else:
                    sat_score = int(round(dept_avg.get("satisfaction_score", global_score_mean["satisfaction_score"])))
                    is_score_imputed = True

                if "편의성" in parsed_scores and pd.notna(parsed_scores["편의성"]):
                    usa_score = int(parsed_scores["편의성"])
                else:
                    usa_score = int(round(dept_avg.get("usability_score", global_score_mean["usability_score"])))
                    is_score_imputed = True

                if "속도" in parsed_scores and pd.notna(parsed_scores["속도"]):
                    spd_score = int(parsed_scores["속도"])
                else:
                    spd_score = int(round(dept_avg.get("speed_score", global_score_mean["speed_score"])))
                    is_score_imputed = True

            # 4. 수기 메모 정제 (누락 시 '확인필요'로 대체 표기)
            raw_note = str(row.get("extracted_note", "")).strip()
            if not raw_note or raw_note.lower() == "nan":
                cleaned_note = "확인필요"
            else:
                cleaned_note = raw_note

            # 상태 판정
            if cleaned_note == "확인필요":
                status = "확인필요"
            elif is_amount_imputed or is_score_imputed or is_date_imputed:
                status = "보완완료"
            else:
                status = "정상"

            cleaned_records.append({
                "record_id": record_id,
                "document_type": doc_type,
                "image_filename": img_file,
                "doc_date": cleaned_date,
                "organization_or_dept": store_or_dept,
                "category": category,
                "total_amount": cleaned_amount,
                "is_amount_imputed": is_amount_imputed,
                "satisfaction_score": sat_score,
                "usability_score": usa_score,
                "speed_score": spd_score,
                "is_score_imputed": is_score_imputed,
                "handwritten_note": cleaned_note,
                "confidence": row.get("confidence", 0.95),
                "status": status,
                "has_noise": bool(row.get("has_noise", False)),
                "is_low_resolution": bool(row.get("is_low_resolution", False)),
            })

        cleaned_df = pd.DataFrame(cleaned_records)
        return cleaned_df

    def save(self, df: pd.DataFrame) -> None:
        """정제 결과를 엑셀(서식 포함) 및 CSV로 저장"""
        self.output_xlsx.parent.mkdir(parents=True, exist_ok=True)
        
        # CSV 저장
        df.to_csv(self.output_csv, index=False, encoding="utf-8-sig")

        # Excel 저장 (스타일 적용)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "정제_OCR_데이터셋"
        ws.views.sheetView[0].showGridLines = True

        header_font = Font(name="Malgun Gothic", size=10, bold=True, color="FFFFFF")
        cell_font = Font(name="Malgun Gothic", size=9)
        header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        
        # 상태별 강조 색상
        normal_fill = PatternFill(start_color="F0FDF4", end_color="F0FDF4", fill_type="solid") # 연녹색
        imputed_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid") # 연황색
        review_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid") # 연적색

        border = Border(
            left=Side(style="thin", color="CBD5E1"),
            right=Side(style="thin", color="CBD5E1"),
            top=Side(style="thin", color="CBD5E1"),
            bottom=Side(style="thin", color="CBD5E1"),
        )

        cols = df.columns.tolist()
        for col_idx, col_name in enumerate(cols, 1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        for row_idx, r in enumerate(df.itertuples(index=False), 2):
            status_val = getattr(r, "status", "")
            for col_idx, val in enumerate(r, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val if pd.notna(val) else "")
                cell.font = cell_font
                cell.border = border
                
                # 상태 컬럼 강조
                if cols[col_idx - 1] == "status":
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                    if status_val == "정상":
                        cell.fill = normal_fill
                    elif status_val == "보완완료":
                        cell.fill = imputed_fill
                    elif status_val == "확인필요":
                        cell.fill = review_fill

        # 열 너비 자동 조정
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

        wb.save(self.output_xlsx)

    def run_and_save(self) -> pd.DataFrame:
        """정제 실행 및 저장"""
        df = self.clean_and_impute()
        self.save(df)
        return df
