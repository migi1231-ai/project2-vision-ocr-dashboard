"""
멀티모달 OCR 분석 대시보드 (Executive Edition)
- 상단 제목: '멀티모달 OCR 분석 대시보드'
- KPI 카드: 4개 가로 배치 (전체 문서 수, OCR 성공률, 결측치 보완 건수, 평균 신뢰도)
- 테마 색상: 프리미엄 네이비(#0F172A, #1E293B), 화이트(#FFFFFF), 민트(#0D9488, #14B8A6)
- 필터: 사이드바에서 문서 유형 및 소속 부서/상호명 선택
- 데이터 테이블: 검색 기능 및 행 수 제한 필터(상위 10/20/50건/전체)를 통한 최적화된 길이 제공
"""

from __future__ import annotations

import os
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# 1. 페이지 설정
st.set_page_config(
    page_title="멀티모달 OCR 분석 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 2. 경영진 보고용 커스텀 스타일 (Navy, White, Mint Theme)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* 전체 배경 톤 */
    .stApp {
        background-color: #F8FAFC;
    }
    
    /* 상단 헤더 컨테이너 */
    .executive-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        padding: 28px 36px;
        border-radius: 14px;
        margin-bottom: 24px;
        color: #FFFFFF;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.12);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .header-main-title {
        font-size: 28px;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0;
        letter-spacing: -0.6px;
    }
    .header-sub-title {
        font-size: 14px;
        color: #94A3B8;
        margin-top: 6px;
        margin-bottom: 0;
        font-weight: 400;
    }
    .header-badge {
        background-color: rgba(13, 148, 136, 0.2);
        border: 1px solid #0D9488;
        color: #2DD4BF;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
    }
    
    /* 4대 KPI 카드 (가로 배치) */
    .kpi-wrapper {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 20px 22px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        border-top: 4px solid #0D9488;
        transition: all 0.25s ease;
    }
    .kpi-wrapper:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
        border-top: 4px solid #14B8A6;
    }
    .kpi-label {
        font-size: 13px;
        font-weight: 600;
        color: #64748B;
        margin-bottom: 6px;
        letter-spacing: -0.2px;
    }
    .kpi-main-val {
        font-size: 32px;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.8px;
        line-height: 1.1;
    }
    .kpi-unit {
        font-size: 16px;
        font-weight: 600;
        color: #64748B;
        margin-left: 2px;
    }
    .kpi-sub-text {
        font-size: 12px;
        color: #0D9488;
        font-weight: 600;
        margin-top: 8px;
    }
    
    /* 섹션 박스 */
    .content-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 20px 24px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        margin-bottom: 20px;
    }
    .section-title {
        font-size: 17px;
        font-weight: 700;
        color: #0F172A;
        margin: 0 0 16px 0;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_clean_dataset() -> pd.DataFrame:
    """정제된 OCR 엑셀 데이터셋 로드"""
    base_dir = Path(__file__).resolve().parent.parent
    xlsx_path = base_dir / "data/processed/ocr_cleaned_dataset.xlsx"
    csv_path = base_dir / "data/processed/ocr_cleaned_dataset.csv"

    if xlsx_path.exists():
        df = pd.read_excel(xlsx_path)
    elif csv_path.exists():
        df = pd.read_csv(csv_path)
    else:
        st.error("정제된 데이터셋(ocr_cleaned_dataset.xlsx)을 찾을 수 없습니다. 정제 스크립트를 먼저 실행해주세요.")
        return pd.DataFrame()

    return df


def main():
    df = load_clean_dataset()
    if df.empty:
        st.stop()

    # 1. 상단 경영진 헤더
    st.markdown(
        """
        <div class="executive-header">
            <div>
                <h1 class="header-main-title">멀티모달 OCR 분석 대시보드</h1>
                <p class="header-sub-title">Project 2 : 비전 AI 기반 영수증 · 설문지 자동 추출 및 결측치 보간 품질 리포트</p>
            </div>
            <div class="header-badge">
                경영진 보고용 (Executive Summary)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. 사이드바 필터 (문서 유형, 부서/상호명)
    st.sidebar.markdown("### 🎛️ 데이터 필터링")
    
    # 2-1. 문서 유형 선택 (전체, 영수증, 설문지)
    doc_type_mapping = {
        "전체 (All)": "ALL",
        "영수증 (Receipts)": "receipt",
        "수기 설문지 (Surveys)": "survey",
    }
    selected_type_label = st.sidebar.selectbox(
        "문서 유형 선택",
        list(doc_type_mapping.keys()),
        index=0,
    )
    selected_doc_type = doc_type_mapping[selected_type_label]

    filtered_df = df.copy()
    if selected_doc_type != "ALL":
        filtered_df = filtered_df[filtered_df["document_type"] == selected_doc_type]

    # 2-2. 소속 부서 / 상호명 선택 (동적 연동)
    dept_options = ["전체 (All)"] + sorted(
        [str(x) for x in filtered_df["organization_or_dept"].dropna().unique() if str(x).strip()]
    )
    selected_dept = st.sidebar.selectbox("소속 부서 / 상호명 선택", dept_options, index=0)
    if selected_dept != "전체 (All)":
        filtered_df = filtered_df[filtered_df["organization_or_dept"] == selected_dept]

    # 2-3. 인식 상태 필터
    status_options = ["전체 상태", "정상 (Clean)", "보완완료 (Imputed)", "확인필요 (Review)"]
    selected_status = st.sidebar.selectbox("인식 상태 필터", status_options, index=0)
    if selected_status == "정상 (Clean)":
        filtered_df = filtered_df[filtered_df["status"] == "정상"]
    elif selected_status == "보완완료 (Imputed)":
        filtered_df = filtered_df[filtered_df["status"] == "보완완료"]
    elif selected_status == "확인필요 (Review)":
        filtered_df = filtered_df[filtered_df["status"] == "확인필요"]

    # 2-4. 화질 조건 필터
    quality_filter = st.sidebar.radio(
        "이미지 화질 조건",
        ["전체 화질", "일반 화질 (Clean)", "저해상도/노이즈 화질"],
    )
    if quality_filter == "일반 화질 (Clean)":
        filtered_df = filtered_df[(~filtered_df["has_noise"]) & (~filtered_df["is_low_resolution"])]
    elif quality_filter == "저해상도/노이즈 화질":
        filtered_df = filtered_df[(filtered_df["has_noise"]) | (filtered_df["is_low_resolution"])]

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**현재 조회 레코드:** **{len(filtered_df)}** 건 / 총 {len(df)} 건")
    if st.sidebar.button("🔄 필터 조건 초기화"):
        st.rerun()

    # 3. 4대 KPI 카드 (가로 4열 배치)
    total_docs = len(filtered_df)
    normal_count = (filtered_df["status"] == "정상").sum()
    imputed_count = (filtered_df["status"] == "보완완료").sum()
    review_count = (filtered_df["status"] == "확인필요").sum()
    success_rate = ((total_docs - review_count) / total_docs * 100) if total_docs > 0 else 0
    avg_confidence = (filtered_df["confidence"].mean() * 100) if total_docs > 0 else 0

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    with kpi1:
        st.markdown(
            f"""
            <div class="kpi-wrapper">
                <div class="kpi-label">전체 문서 수</div>
                <div class="kpi-main-val">{total_docs:,}<span class="kpi-unit">건</span></div>
                <div class="kpi-sub-text">영수증 {(filtered_df['document_type']=='receipt').sum()}건 · 설문지 {(filtered_df['document_type']=='survey').sum()}건</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with kpi2:
        st.markdown(
            f"""
            <div class="kpi-wrapper">
                <div class="kpi-label">OCR 성공률</div>
                <div class="kpi-main-val">{success_rate:.1f}<span class="kpi-unit">%</span></div>
                <div class="kpi-sub-text">정상 {normal_count}건 · 보완 {imputed_count}건</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with kpi3:
        st.markdown(
            f"""
            <div class="kpi-wrapper">
                <div class="kpi-label">결측치 보완 건수</div>
                <div class="kpi-main-val">{imputed_count:,}<span class="kpi-unit">건</span></div>
                <div class="kpi-sub-text">금액/점수 자동 규칙 보간 완료</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with kpi4:
        st.markdown(
            f"""
            <div class="kpi-wrapper">
                <div class="kpi-label">평균 모델 신뢰도</div>
                <div class="kpi-main-val">{avg_confidence:.1f}<span class="kpi-unit">%</span></div>
                <div class="kpi-sub-text">확인 필요 대상 {review_count}건 감지</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='margin-top: 24px;'></div>", unsafe_allow_html=True)

    # 4. 차트 영역 (네이비 / 화이트 / 민트 테마)
    col_chart_left, col_chart_right = st.columns([1, 1])

    with col_chart_left:
        st.markdown('<div class="content-box">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">💳 영수증 카테고리별 총 금액 (도넛 차트)</div>', unsafe_allow_html=True)
        receipt_df = filtered_df[filtered_df["document_type"] == "receipt"].copy()
        if not receipt_df.empty and receipt_df["total_amount"].dropna().sum() > 0:
            cat_sum = (
                receipt_df.groupby("category", as_index=False)["total_amount"]
                .sum()
                .sort_values(by="total_amount", ascending=False)
            )
            fig_donut = px.pie(
                cat_sum,
                values="total_amount",
                names="category",
                hole=0.55,
                color_discrete_sequence=["#0F172A", "#0D9488", "#14B8A6", "#38BDF8", "#64748B", "#94A3B8"],
            )
            fig_donut.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate="<b>%{label}</b><br>총액: ₩%{value:,.0f}<br>비율: %{percent}",
            )
            fig_donut.update_layout(
                margin=dict(t=10, b=10, l=10, r=10),
                height=300,
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig_donut, use_container_width=True)
        else:
            st.info("선택된 필터 조건에 해당하는 영수증 지출 데이터가 없습니다.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_chart_right:
        st.markdown('<div class="content-box">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 설문 부서별 평균 만족도 막대 차트</div>', unsafe_allow_html=True)
        survey_df = filtered_df[filtered_df["document_type"] == "survey"].copy()
        if not survey_df.empty:
            dept_scores = (
                survey_df.groupby("organization_or_dept", as_index=False)[
                    ["satisfaction_score", "usability_score", "speed_score"]
                ]
                .mean()
                .sort_values(by="satisfaction_score", ascending=False)
            )
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                x=dept_scores["organization_or_dept"],
                y=dept_scores["satisfaction_score"],
                name="전체만족도",
                marker_color="#0D9488",
            ))
            fig_bar.add_trace(go.Bar(
                x=dept_scores["organization_or_dept"],
                y=dept_scores["usability_score"],
                name="사용편의성",
                marker_color="#0F172A",
            ))
            fig_bar.add_trace(go.Bar(
                x=dept_scores["organization_or_dept"],
                y=dept_scores["speed_score"],
                name="응답속도",
                marker_color="#38BDF8",
            ))
            fig_bar.update_layout(
                barmode="group",
                margin=dict(t=10, b=10, l=10, r=10),
                height=300,
                yaxis=dict(range=[0, 5.5], title="점수 (1~5점)"),
                xaxis=dict(title=""),
                legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("선택된 필터 조건에 해당하는 설문지 점수 데이터가 없습니다.")
        st.markdown('</div>', unsafe_allow_html=True)

    # 5. 화질별 OCR 성공률 비교 차트
    st.markdown('<div class="content-box">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">⚡ 저해상도 이미지와 일반 이미지의 OCR 성공률 비교</div>', unsafe_allow_html=True)
    
    clean_docs = df[(~df["has_noise"]) & (~df["is_low_resolution"])]
    noise_docs = df[df["has_noise"]]
    lowres_docs = df[df["is_low_resolution"]]

    comp_rows = []
    for grp_name, sub in [
        ("일반 이미지 (Clean)", clean_docs),
        ("오염 노이즈 (Noise)", noise_docs),
        ("저해상도 (Low-Res)", lowres_docs),
    ]:
        n_total = len(sub)
        n_fail = (sub["status"] == "확인필요").sum()
        s_pct = ((n_total - n_fail) / n_total * 100) if n_total > 0 else 0
        c_pct = (sub["confidence"].mean() * 100) if n_total > 0 else 0
        comp_rows.append({
            "화질 조건": grp_name,
            "성공률 (%)": round(s_pct, 1),
            "평균 신뢰도 (%)": round(c_pct, 1),
            "문서 수": n_total,
        })

    comp_df = pd.DataFrame(comp_rows)
    fig_comp = px.bar(
        comp_df,
        x="화질 조건",
        y=["성공률 (%)", "평균 신뢰도 (%)"],
        barmode="group",
        color_discrete_sequence=["#0D9488", "#0F172A"],
        text_auto=True,
    )
    fig_comp.update_layout(
        margin=dict(t=10, b=10, l=10, r=10),
        height=260,
        yaxis=dict(range=[0, 115], title="비율 (%)"),
        xaxis=dict(title=""),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
    )
    st.plotly_chart(fig_comp, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # 6. 표 필터링 및 집중 검토 테이블 (길이 제어 제공)
    st.markdown('<div class="content-box">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 데이터 조회 및 OCR 실패/확인필요 목록 검토</div>', unsafe_allow_html=True)

    # 테이블 검색 및 표시 행 수 필터
    t_col1, t_col2 = st.columns([2, 1])
    with t_col1:
        search_keyword = st.text_input("🔍 표 내부 검색 (ID, 상호명, 부서명, 메모 키워드 입력)", "")
    with t_col2:
        display_limit = st.selectbox("표시 행 수 제한 (Table Row Limit)", ["상위 10건", "상위 20건", "상위 50건", "전체 보기"], index=1)

    limit_map = {"상위 10건": 10, "상위 20건": 20, "상위 50건": 50, "전체 보기": None}
    row_limit = limit_map[display_limit]

    disp_cols = [
        "record_id", "document_type", "doc_date", "organization_or_dept",
        "category", "total_amount", "satisfaction_score", "handwritten_note",
        "confidence", "status", "has_noise", "is_low_resolution"
    ]

    tab_review, tab_all = st.tabs(["🚨 OCR 실패 및 확인필요 목록", "📑 전체 정제 데이터셋"])

    # 키워드 필터링 적용
    table_df = filtered_df.copy()
    if search_keyword.strip():
        kw = search_keyword.strip().lower()
        mask = (
            table_df["record_id"].astype(str).str.lower().str.contains(kw)
            | table_df["organization_or_dept"].astype(str).str.lower().str.contains(kw)
            | table_df["handwritten_note"].astype(str).str.lower().str.contains(kw)
            | table_df["category"].astype(str).str.lower().str.contains(kw)
        )
        table_df = table_df[mask]

    with tab_review:
        review_target = table_df[table_df["status"].isin(["확인필요", "보완완료"])].copy()
        if not review_target.empty:
            shown_review = review_target[disp_cols] if row_limit is None else review_target[disp_cols].head(row_limit)
            st.dataframe(
                shown_review.sort_values(by="status", ascending=False),
                use_container_width=True,
                height=260,
            )
            st.caption(f"조회된 집중 검토 대상: {len(review_target)}건 (현재 {len(shown_review)}건 표시 중)")
        else:
            st.success("선택된 필터 조건에 해당하는 '확인필요' 또는 '보완완료' 항목이 없습니다.")

    with tab_all:
        shown_all = table_df[disp_cols] if row_limit is None else table_df[disp_cols].head(row_limit)
        st.dataframe(
            shown_all,
            use_container_width=True,
            height=300,
        )
        st.caption(f"조회된 전체 데이터: {len(table_df)}건 (현재 {len(shown_all)}건 표시 중)")

    st.markdown('</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
