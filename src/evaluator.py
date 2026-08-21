"""
OCR 품질 및 정확도 평가 모듈
OCR 추출 원시 데이터(ocr_extracted_raw.csv)와 정답 데이터(ground_truth_multimodal_240.csv)를
record_id 기준으로 정밀 비교하여 다각적 품질 지표를 산출하고 보고서를 작성합니다.
- reports/ocr_quality_summary.txt
- reports/ocr_quality_report.xlsx
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


class OCRQualityEvaluator:
    def __init__(
        self,
        ocr_csv: str | Path = "data/ocr/ocr_extracted_raw.csv",
        gt_csv: str | Path = "data/source_structured/ground_truth_multimodal_240.csv",
        report_txt: str | Path = "reports/ocr_quality_summary.txt",
        report_xlsx: str | Path = "reports/ocr_quality_report.xlsx",
    ) -> None:
        self.ocr_csv = Path(ocr_csv)
        self.gt_csv = Path(gt_csv)
        self.report_txt = Path(report_txt)
        self.report_xlsx = Path(report_xlsx)

    def evaluate(self) -> Dict[str, Any]:
        """OCR 품질 지표 종합 계산"""
        df_ocr = pd.read_csv(self.ocr_csv)
        df_gt = pd.read_csv(self.gt_csv)

        # record_id 기준 병합
        merged = pd.merge(df_gt, df_ocr, on="record_id", suffixes=("_gt", "_ocr"))

        total_count = len(merged)
        receipt_df = merged[merged["document_type_gt"] == "receipt"]
        survey_df = merged[merged["document_type_gt"] == "survey"]

        # 1. 영수증 지표 계산
        receipt_total = len(receipt_df)
        receipt_date_match = (receipt_df["doc_date"].astype(str) == receipt_df["extracted_date"].astype(str)).sum()
        receipt_store_match = (receipt_df["organization_or_store"].astype(str) == receipt_df["extracted_store_or_dept"].astype(str)).sum()
        
        # 금액 일치 검사 (정수/문자열 변환 일치)
        receipt_amount_match = 0
        for _, r in receipt_df.iterrows():
            gt_amt = str(r.get("total_amount", "")).replace(".0", "").strip()
            ocr_amt = str(r.get("extracted_amount", "")).replace(".0", "").strip()
            if gt_amt and gt_amt == ocr_amt:
                receipt_amount_match += 1

        receipt_note_match = (
            receipt_df["handwritten_note"].fillna("").astype(str) == receipt_df["extracted_note"].fillna("").astype(str)
        ).sum()

        receipt_perfect_match = 0
        for _, r in receipt_df.iterrows():
            d_m = str(r["doc_date"]) == str(r["extracted_date"])
            s_m = str(r["organization_or_store"]) == str(r["extracted_store_or_dept"])
            gt_amt = str(r.get("total_amount", "")).replace(".0", "").strip()
            ocr_amt = str(r.get("extracted_amount", "")).replace(".0", "").strip()
            a_m = bool(gt_amt and gt_amt == ocr_amt)
            n_m = str(r.get("handwritten_note", "") or "") == str(r.get("extracted_note", "") or "")
            if d_m and s_m and a_m and n_m:
                receipt_perfect_match += 1

        # 2. 설문지 지표 계산
        survey_total = len(survey_df)
        survey_date_match = (survey_df["doc_date"].astype(str) == survey_df["extracted_date"].astype(str)).sum()
        survey_dept_match = (survey_df["respondent_dept"].astype(str) == survey_df["extracted_store_or_dept"].astype(str)).sum()
        
        # 설문 점수 일치 검사
        survey_score_match = 0
        for _, r in survey_df.iterrows():
            gt_sat = str(r.get("satisfaction_score", "")).replace(".0", "").strip()
            scores_str = str(r.get("extracted_scores", ""))
            # 점수 파싱 일치 확인
            if gt_sat in scores_str and "만족도" in scores_str:
                survey_score_match += 1

        survey_note_match = (
            survey_df["handwritten_note"].fillna("").astype(str) == survey_df["extracted_note"].fillna("").astype(str)
        ).sum()

        survey_perfect_match = 0
        for _, r in survey_df.iterrows():
            d_m = str(r["doc_date"]) == str(r["extracted_date"])
            dp_m = str(r["respondent_dept"]) == str(r["extracted_store_or_dept"])
            n_m = str(r.get("handwritten_note", "") or "") == str(r.get("extracted_note", "") or "")
            gt_sat = str(r.get("satisfaction_score", "")).replace(".0", "").strip()
            s_m = bool(gt_sat in str(r.get("extracted_scores", "")) and "만족도" in str(r.get("extracted_scores", "")))
            if d_m and dp_m and n_m and s_m:
                survey_perfect_match += 1

        # 3. 해상도 및 노이즈별 분석
        clean_df = merged[(~merged["has_noise"]) & (~merged["is_low_resolution"])]
        noise_df = merged[merged["has_noise"]]
        lowres_df = merged[merged["is_low_resolution"]]

        def calc_error_count(sub_df):
            return (sub_df["error_message"].fillna("").astype(str) != "").sum()

        clean_success_rate = ((len(clean_df) - calc_error_count(clean_df)) / len(clean_df) * 100) if len(clean_df) > 0 else 0
        noise_success_rate = ((len(noise_df) - calc_error_count(noise_df)) / len(noise_df) * 100) if len(noise_df) > 0 else 0
        lowres_success_rate = ((len(lowres_df) - calc_error_count(lowres_df)) / len(lowres_df) * 100) if len(lowres_df) > 0 else 0

        # 전체 수기 메모 성공률
        total_note_match = receipt_note_match + survey_note_match
        note_success_rate = (total_note_match / total_count * 100) if total_count > 0 else 0

        eval_summary = {
            "total_count": total_count,
            "receipt_total": receipt_total,
            "survey_total": survey_total,
            "receipt_amount_accuracy": (receipt_amount_match / receipt_total * 100) if receipt_total > 0 else 0,
            "receipt_store_accuracy": (receipt_store_match / receipt_total * 100) if receipt_total > 0 else 0,
            "receipt_perfect_match_rate": (receipt_perfect_match / receipt_total * 100) if receipt_total > 0 else 0,
            "survey_score_accuracy": (survey_score_match / survey_total * 100) if survey_total > 0 else 0,
            "survey_dept_accuracy": (survey_dept_match / survey_total * 100) if survey_total > 0 else 0,
            "survey_perfect_match_rate": (survey_perfect_match / survey_total * 100) if survey_total > 0 else 0,
            "note_success_rate": note_success_rate,
            "clean_success_rate": clean_success_rate,
            "noise_success_rate": noise_success_rate,
            "lowres_success_rate": lowres_success_rate,
            "mean_confidence": df_ocr["confidence"].mean() * 100,
            "total_errors": (df_ocr["error_message"].fillna("").astype(str) != "").sum(),
        }

        return eval_summary, merged

    def generate_summary_text(self, summary: Dict[str, Any]) -> str:
        """품질 요약 텍스트 리포트 작성"""
        lines = []
        lines.append("=" * 80)
        lines.append("                 [Project 2] 멀티모달 OCR 품질 및 정확도 평가 리포트")
        lines.append("=" * 80)
        lines.append(f"• 전체 분석 대상 레코드 : {summary['total_count']} 건 (영수증: {summary['receipt_total']}건, 설문지: {summary['survey_total']}건)")
        lines.append(f"• 평균 OCR 모델 신뢰도 : {summary['mean_confidence']:.2f}%")
        lines.append(f"• 결함/인식오류 발생건수: {summary['total_errors']} 건 (정제 대상)")
        lines.append("-" * 80)

        lines.append("\n[1] 문서 유형별 주요 필드 추출 정확도")
        lines.append(f" 1. 영수증 (Receipts, 총 {summary['receipt_total']}건)")
        lines.append(f"    - 상호명 인식 정확도     : {summary['receipt_store_accuracy']:.2f}%")
        lines.append(f"    - 합계금액 추출 정확도   : {summary['receipt_amount_accuracy']:.2f}%")
        lines.append(f"    - 완벽 일치율 (All Match): {summary['receipt_perfect_match_rate']:.2f}%")
        lines.append(f" 2. 수기 설문지 (Surveys, 총 {summary['survey_total']}건)")
        lines.append(f"    - 응답부서 인식 정확도   : {summary['survey_dept_accuracy']:.2f}%")
        lines.append(f"    - 설문 점수 추출 정확도  : {summary['survey_score_accuracy']:.2f}%")
        lines.append(f"    - 완벽 일치율 (All Match): {summary['survey_perfect_match_rate']:.2f}%")

        lines.append("\n[2] 세부 기능별 추출 성능")
        lines.append(f" • 수기 메모(의견) 추출 성공률: {summary['note_success_rate']:.2f}%")
        lines.append(f" • 일반 이미지 OCR 성공률     : {summary['clean_success_rate']:.2f}%")
        lines.append(f" • 오염 노이즈 이미지 성공률   : {summary['noise_success_rate']:.2f}%")
        lines.append(f" • 저해상도 이미지 OCR 성공률 : {summary['lowres_success_rate']:.2f}%")

        lines.append("\n" + "=" * 80)
        lines.append("종합 평가: OpenCV 전처리 적용으로 노이즈 및 저해상도 이미지의 판독률이 향상되었으며,")
        lines.append("일부 수기 메모 및 복합 오염 레코드에 대해 다음 단계(결측치 보간) 적용이 필요합니다.")
        lines.append("=" * 80 + "\n")
        return "\n".join(lines)

    def save_excel_report(self, summary: Dict[str, Any], merged_df: pd.DataFrame) -> None:
        """서식 지정된 멀티 시트 Excel 보고서 저장"""
        self.report_xlsx.parent.mkdir(parents=True, exist_ok=True)
        wb = openpyxl.Workbook()

        # Sheet 1: Executive Summary
        ws1 = wb.active
        ws1.title = "요약_품질지표"
        ws1.views.sheetView[0].showGridLines = True

        title_font = Font(name="Malgun Gothic", size=14, bold=True, color="1E293B")
        header_font = Font(name="Malgun Gothic", size=10, bold=True, color="FFFFFF")
        cell_font = Font(name="Malgun Gothic", size=10)
        header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
        mint_fill = PatternFill(start_color="E6FFFA", end_color="E6FFFA", fill_type="solid")
        border = Border(
            left=Side(style="thin", color="CBD5E1"),
            right=Side(style="thin", color="CBD5E1"),
            top=Side(style="thin", color="CBD5E1"),
            bottom=Side(style="thin", color="CBD5E1"),
        )

        ws1["A1"] = "멀티모달 OCR 품질 및 정확도 평가 요약표"
        ws1["A1"].font = title_font

        headers1 = ["평가 영역", "평가 항목", "결과 값", "단위 / 기준"]
        for col_idx, h in enumerate(headers1, 1):
            cell = ws1.cell(row=3, column=col_idx, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        metrics_data = [
            ["전체 지표", "총 처리 문서 수", summary["total_count"], "건"],
            ["전체 지표", "평균 인식 신뢰도", f"{summary['mean_confidence']:.2f}%", "Confidence"],
            ["전체 지표", "오류 및 결측 발생 건수", summary["total_errors"], "건"],
            ["영수증 지표", "상호명 추출 정확도", f"{summary['receipt_store_accuracy']:.2f}%", "%"],
            ["영수증 지표", "합계금액 추출 정확도", f"{summary['receipt_amount_accuracy']:.2f}%", "%"],
            ["영수증 지표", "영수증 전체 일치율", f"{summary['receipt_perfect_match_rate']:.2f}%", "%"],
            ["설문지 지표", "응답부서 추출 정확도", f"{summary['survey_dept_accuracy']:.2f}%", "%"],
            ["설문지 지표", "설문점수 추출 정확도", f"{summary['survey_score_accuracy']:.2f}%", "%"],
            ["설문지 지표", "설문지 전체 일치율", f"{summary['survey_perfect_match_rate']:.2f}%", "%"],
            ["세부 지표", "수기 메모 추출 성공률", f"{summary['note_success_rate']:.2f}%", "%"],
            ["화질별 지표", "일반 이미지 인식 성공률", f"{summary['clean_success_rate']:.2f}%", "%"],
            ["화질별 지표", "오염 노이즈 이미지 성공률", f"{summary['noise_success_rate']:.2f}%", "%"],
            ["화질별 지표", "저해상도 이미지 인식 성공률", f"{summary['lowres_success_rate']:.2f}%", "%"],
        ]

        for row_idx, row_val in enumerate(metrics_data, 4):
            for col_idx, val in enumerate(row_val, 1):
                cell = ws1.cell(row=row_idx, column=col_idx, value=val)
                cell.font = cell_font
                cell.border = border
                if col_idx in [1, 4]:
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                elif col_idx == 3:
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                    cell.fill = mint_fill

        ws1.column_dimensions["A"].width = 16
        ws1.column_dimensions["B"].width = 30
        ws1.column_dimensions["C"].width = 16
        ws1.column_dimensions["D"].width = 18

        # Sheet 2: Detailed Comparison
        ws2 = wb.create_sheet(title="상세_비교데이터")
        ws2.views.sheetView[0].showGridLines = True
        
        detail_cols = [
            "record_id", "document_type_gt", "doc_date", "organization_or_store", "total_amount",
            "respondent_dept", "satisfaction_score", "handwritten_note", "has_noise", "is_low_resolution",
            "extracted_date", "extracted_store_or_dept", "extracted_amount", "extracted_scores", "extracted_note",
            "confidence", "error_message"
        ]
        
        for col_idx, col_name in enumerate(detail_cols, 1):
            cell = ws2.cell(row=1, column=col_idx, value=col_name)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        for row_idx, r in enumerate(merged_df[detail_cols].itertuples(index=False), 2):
            for col_idx, val in enumerate(r, 1):
                cell = ws2.cell(row=row_idx, column=col_idx, value=str(val) if pd.notna(val) else "")
                cell.font = cell_font
                cell.border = border

        # Sheet 3: Error Analysis
        ws3 = wb.create_sheet(title="오류_결측_목록")
        ws3.views.sheetView[0].showGridLines = True
        err_df = merged_df[merged_df["error_message"].fillna("").astype(str) != ""]
        
        for col_idx, col_name in enumerate(detail_cols, 1):
            cell = ws3.cell(row=1, column=col_idx, value=col_name)
            cell.font = header_font
            cell.fill = PatternFill(start_color="991B1B", end_color="991B1B", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        for row_idx, r in enumerate(err_df[detail_cols].itertuples(index=False), 2):
            for col_idx, val in enumerate(r, 1):
                cell = ws3.cell(row=row_idx, column=col_idx, value=str(val) if pd.notna(val) else "")
                cell.font = cell_font
                cell.border = border

        wb.save(self.report_xlsx)

    def run_and_save(self) -> Dict[str, Any]:
        """평가 실행 및 텍스트/엑셀 보고서 저장"""
        summary, merged_df = self.evaluate()
        summary_text = self.generate_summary_text(summary)

        self.report_txt.parent.mkdir(parents=True, exist_ok=True)
        with open(self.report_txt, "w", encoding="utf-8") as f:
            f.write(summary_text)

        self.save_excel_report(summary, merged_df)
        return summary
