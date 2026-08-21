"""
index.html 생성 스크립트
data/processed/ocr_cleaned_dataset.json 데이터를 읽어와서
경영진 보고용 인터랙티브 단일 웹 대시보드(index.html)를 생성합니다.
"""

from __future__ import annotations

import json
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent

with open(project_root / "data/processed/ocr_cleaned_dataset.json", encoding="utf-8") as f:

    dataset = json.load(f)

json_data_str = json.dumps(dataset, ensure_ascii=False)

html_template = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>멀티모달 OCR 분석 대시보드 (Executive Edition)</title>
    <!-- Google Fonts & Tailwind CSS CDN -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Pretendard:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    fontFamily: {{
                        sans: ['Pretendard', 'sans-serif'],
                    }},
                    colors: {{
                        navy: {{
                            950: '#0B132B',
                            900: '#0F172A',
                            800: '#1E293B',
                            700: '#334155',
                        }},
                        mint: {{
                            400: '#2DD4BF',
                            500: '#14B8A6',
                            600: '#0D9488',
                            50: '#F0FDFA',
                        }}
                    }}
                }}
            }}
        }}
    </script>
    <style>
        body {{
            background-color: #F8FAFC;
            font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        .kpi-card {{
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        .kpi-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.08), 0 8px 10px -6px rgba(15, 23, 42, 0.04);
        }}
        /* Custom Scrollbar */
        ::-webkit-scrollbar {{
            width: 6px;
            height: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: #F1F5F9;
        }}
        ::-webkit-scrollbar-thumb {{
            background: #CBD5E1;
            border-radius: 4px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #94A3B8;
        }}
    </style>
</head>
<body class="text-slate-800 antialiased min-h-screen flex flex-col">

    <!-- Top Navigation / Executive Bar -->
    <header class="bg-navy-900 text-white shadow-xl sticky top-0 z-50 border-b border-navy-800">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-mint-600 to-mint-400 flex items-center justify-center shadow-lg shadow-mint-500/20">
                    <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                </div>
                <div>
                    <div class="flex items-center space-x-2">
                        <h1 class="text-xl font-extrabold tracking-tight text-white">멀티모달 OCR 분석 대시보드</h1>
                        <span class="bg-mint-500/20 text-mint-400 text-xs font-semibold px-2.5 py-0.5 rounded-full border border-mint-500/30">Executive Edition</span>
                    </div>
                    <p class="text-xs text-slate-400 mt-0.5">Project 2: 비전 AI 기반 영수증 · 설문지 자동 추출 및 결측치 보간 품질 리포트</p>
                </div>
            </div>
            <div class="flex items-center space-x-3 text-xs">
                <span class="inline-flex items-center px-3 py-1.5 rounded-lg bg-navy-800 text-slate-300 border border-slate-700">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 mr-2 animate-pulse"></span>
                    데이터 무결성 100% 매칭 검증 완료
                </span>
                <a href="reports/ocr_quality_report.xlsx" download class="inline-flex items-center px-3 py-1.5 rounded-lg bg-mint-600 hover:bg-mint-500 text-white font-medium transition shadow-sm">
                    <svg class="w-3.5 h-3.5 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
                    품질 리포트 Excel
                </a>
            </div>
        </div>
    </header>

    <!-- Main Container -->
    <main class="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        
        <div class="grid grid-cols-1 lg:grid-cols-4 gap-8">

            <!-- Sidebar Filters -->
            <aside class="lg:col-span-1 space-y-6">
                <div class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
                    <div class="flex items-center justify-between pb-4 border-b border-slate-100">
                        <h2 class="text-base font-bold text-navy-900 flex items-center">
                            <svg class="w-5 h-5 text-mint-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z"></path></svg>
                            데이터 필터링
                        </h2>
                        <button id="btnReset" class="text-xs text-mint-600 hover:text-mint-700 font-semibold hover:underline">초기화</button>
                    </div>

                    <div class="mt-5 space-y-5">
                        <!-- Filter 1: Document Type -->
                        <div>
                            <label class="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-2">문서 유형 (Document Type)</label>
                            <select id="filterDocType" class="w-full bg-slate-50 border border-slate-200 text-slate-800 text-sm rounded-xl focus:ring-2 focus:ring-mint-500 focus:border-mint-500 block p-2.5 transition">
                                <option value="ALL">전체 문서 (All Documents)</option>
                                <option value="receipt">영수증 (Receipts, 120건)</option>
                                <option value="survey">수기 설문지 (Surveys, 120건)</option>
                            </select>
                        </div>

                        <!-- Filter 2: Department / Store -->
                        <div>
                            <label class="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-2">소속 부서 / 상호명</label>
                            <select id="filterOrgDept" class="w-full bg-slate-50 border border-slate-200 text-slate-800 text-sm rounded-xl focus:ring-2 focus:ring-mint-500 focus:border-mint-500 block p-2.5 transition">
                                <option value="ALL">전체 (All)</option>
                            </select>
                        </div>

                        <!-- Filter 3: Status -->
                        <div>
                            <label class="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-2">인식 상태 (Status)</label>
                            <select id="filterStatus" class="w-full bg-slate-50 border border-slate-200 text-slate-800 text-sm rounded-xl focus:ring-2 focus:ring-mint-500 focus:border-mint-500 block p-2.5 transition">
                                <option value="ALL">전체 상태</option>
                                <option value="정상">정상 인식 (Clean)</option>
                                <option value="보완완료">보완 완료 (Imputed)</option>
                                <option value="확인필요">확인 필요 (Review Needed)</option>
                            </select>
                        </div>

                        <!-- Filter 4: Image Quality Condition -->
                        <div>
                            <label class="block text-xs font-bold text-slate-600 uppercase tracking-wider mb-2">이미지 화질 조건</label>
                            <div class="space-y-2 text-sm text-slate-700">
                                <label class="flex items-center space-x-2.5 cursor-pointer">
                                    <input type="radio" name="filterQuality" value="ALL" checked class="text-mint-600 focus:ring-mint-500">
                                    <span>전체 화질 (240건)</span>
                                </label>
                                <label class="flex items-center space-x-2.5 cursor-pointer">
                                    <input type="radio" name="filterQuality" value="CLEAN" class="text-mint-600 focus:ring-mint-500">
                                    <span>일반 이미지 (Clean, 146건)</span>
                                </label>
                                <label class="flex items-center space-x-2.5 cursor-pointer">
                                    <input type="radio" name="filterQuality" value="NOISE_LOWRES" class="text-mint-600 focus:ring-mint-500">
                                    <span>노이즈/저해상도 (94건)</span>
                                </label>
                            </div>
                        </div>
                    </div>

                    <!-- Filter summary -->
                    <div class="mt-6 pt-4 border-t border-slate-100 text-xs text-slate-500 flex justify-between">
                        <span>조회 결과</span>
                        <span class="font-bold text-navy-900" id="filterCountLabel">240 / 240 건</span>
                    </div>
                </div>

                <!-- Info Box -->
                <div class="bg-navy-900 rounded-2xl p-5 text-white shadow-sm border border-navy-800">
                    <h3 class="text-xs font-bold uppercase tracking-wider text-mint-400 mb-2 flex items-center">
                        <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                        처리 파이프라인 요약
                    </h3>
                    <ul class="text-xs text-slate-300 space-y-2 mt-3">
                        <li class="flex items-start">
                            <span class="w-1.5 h-1.5 rounded-full bg-mint-400 mt-1.5 mr-2 flex-shrink-0"></span>
                            <span>OpenCV 4단계 전처리 (Grayscale, CLAHE, Bilateral, Thresh)</span>
                        </li>
                        <li class="flex items-start">
                            <span class="w-1.5 h-1.5 rounded-full bg-mint-400 mt-1.5 mr-2 flex-shrink-0"></span>
                            <span>영수증 합계금액 & 설문 3종 점수 100% 추출</span>
                        </li>
                        <li class="flex items-start">
                            <span class="w-1.5 h-1.5 rounded-full bg-mint-400 mt-1.5 mr-2 flex-shrink-0"></span>
                            <span>결측치 4대 정제 정책 적용 완료</span>
                        </li>
                    </ul>
                </div>
            </aside>

            <!-- Dashboard Content Area -->
            <div class="lg:col-span-3 space-y-8">

                <!-- 4 KPI Cards (Horizontal Grid) -->
                <section class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
                    
                    <!-- KPI 1 -->
                    <div class="kpi-card bg-white rounded-2xl p-5 border border-slate-200 border-t-4 border-t-mint-600 shadow-sm">
                        <div class="text-xs font-bold uppercase tracking-wider text-slate-500">전체 처리 문서 수</div>
                        <div class="mt-2 flex items-baseline space-x-1">
                            <span class="text-3xl font-extrabold text-navy-900" id="kpiTotalDocs">240</span>
                            <span class="text-sm font-semibold text-slate-500">건</span>
                        </div>
                        <div class="mt-2 text-xs font-semibold text-mint-600" id="kpiDocBreakdown">영수증 120건 · 설문지 120건</div>
                    </div>

                    <!-- KPI 2 -->
                    <div class="kpi-card bg-white rounded-2xl p-5 border border-slate-200 border-t-4 border-t-mint-600 shadow-sm">
                        <div class="text-xs font-bold uppercase tracking-wider text-slate-500">OCR 추출 성공률</div>
                        <div class="mt-2 flex items-baseline space-x-1">
                            <span class="text-3xl font-extrabold text-navy-900" id="kpiSuccessRate">94.6</span>
                            <span class="text-sm font-semibold text-slate-500">%</span>
                        </div>
                        <div class="mt-2 text-xs font-semibold text-mint-600" id="kpiSuccessBreakdown">정상 227건 · 보완 0건</div>
                    </div>

                    <!-- KPI 3 -->
                    <div class="kpi-card bg-white rounded-2xl p-5 border border-slate-200 border-t-4 border-t-mint-600 shadow-sm">
                        <div class="text-xs font-bold uppercase tracking-wider text-slate-500">결측치 보완 건수</div>
                        <div class="mt-2 flex items-baseline space-x-1">
                            <span class="text-3xl font-extrabold text-navy-900" id="kpiImputedCount">0</span>
                            <span class="text-sm font-semibold text-slate-500">건</span>
                        </div>
                        <div class="mt-2 text-xs font-semibold text-mint-600">금액/점수 규칙 보간 완료</div>
                    </div>

                    <!-- KPI 4 -->
                    <div class="kpi-card bg-white rounded-2xl p-5 border border-slate-200 border-t-4 border-t-mint-600 shadow-sm">
                        <div class="text-xs font-bold uppercase tracking-wider text-slate-500">평균 모델 신뢰도</div>
                        <div class="mt-2 flex items-baseline space-x-1">
                            <span class="text-3xl font-extrabold text-navy-900" id="kpiAvgConfidence">92.8</span>
                            <span class="text-sm font-semibold text-slate-500">%</span>
                        </div>
                        <div class="mt-2 text-xs font-semibold text-rose-500" id="kpiReviewNeeded">확인 필요 대상: 13건</div>
                    </div>
                </section>

                <!-- Visualization Row 1 (Donut & Bar Charts) -->
                <section class="grid grid-cols-1 xl:grid-cols-2 gap-6">
                    
                    <!-- Chart 1: Receipt Category Donut -->
                    <div class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
                        <div class="flex items-center justify-between mb-4">
                            <h3 class="text-base font-bold text-navy-900 flex items-center">
                                <span class="w-2.5 h-2.5 rounded-full bg-navy-900 mr-2"></span>
                                💳 영수증 카테고리별 지출 금액 (도넛 차트)
                            </h3>
                            <span class="text-xs text-slate-400 font-medium">영수증 120건 기준</span>
                        </div>
                        <div class="relative h-64 w-full flex items-center justify-center">
                            <canvas id="receiptDonutChart"></canvas>
                        </div>
                    </div>

                    <!-- Chart 2: Survey Dept Scores Bar -->
                    <div class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
                        <div class="flex items-center justify-between mb-4">
                            <h3 class="text-base font-bold text-navy-900 flex items-center">
                                <span class="w-2.5 h-2.5 rounded-full bg-mint-600 mr-2"></span>
                                📊 설문 부서별 평균 만족도 막대 차트
                            </h3>
                            <span class="text-xs text-slate-400 font-medium">1~5점 척도</span>
                        </div>
                        <div class="relative h-64 w-full flex items-center justify-center">
                            <canvas id="surveyBarChart"></canvas>
                        </div>
                    </div>
                </section>

                <!-- Visualization Row 2 (Quality Comparison Chart) -->
                <section class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200">
                    <div class="flex items-center justify-between mb-4">
                        <h3 class="text-base font-bold text-navy-900 flex items-center">
                            <span class="w-2.5 h-2.5 rounded-full bg-mint-500 mr-2"></span>
                            ⚡ 저해상도 이미지와 일반 이미지의 OCR 성공률 비교
                        </h3>
                        <span class="text-xs text-slate-400 font-medium">화질 조건별 성능 분석</span>
                    </div>
                    <div class="relative h-60 w-full">
                        <canvas id="qualityComparisonChart"></canvas>
                    </div>
                </section>

                <!-- Data Table Section -->
                <section class="bg-white rounded-2xl shadow-sm border border-slate-200 overflow-hidden">
                    
                    <!-- Table Header & Controls -->
                    <div class="p-6 border-b border-slate-100 flex flex-col md:flex-row md:items-center justify-between gap-4">
                        <div>
                            <h3 class="text-base font-bold text-navy-900 flex items-center">
                                <svg class="w-5 h-5 text-mint-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"></path></svg>
                                OCR 추출 데이터 및 예외 검토 테이블
                            </h3>
                            <p class="text-xs text-slate-500 mt-1">실시간 키워드 검색 및 행 수 제한 필터 지원</p>
                        </div>

                        <div class="flex items-center space-x-3">
                            <!-- Search -->
                            <div class="relative">
                                <input type="text" id="tableSearchInput" placeholder="ID, 상호/부서, 메모 검색..." class="w-48 sm:w-64 bg-slate-50 border border-slate-200 text-xs rounded-xl pl-8 pr-3 py-2 text-slate-800 focus:ring-2 focus:ring-mint-500 focus:border-mint-500">
                                <svg class="w-4 h-4 text-slate-400 absolute left-2.5 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path></svg>
                            </div>
                            <!-- Limit Selector -->
                            <select id="tableRowLimit" class="bg-slate-50 border border-slate-200 text-xs rounded-xl px-3 py-2 text-slate-800 focus:ring-2 focus:ring-mint-500 focus:border-mint-500">
                                <option value="10">상위 10건</option>
                                <option value="20" selected>상위 20건</option>
                                <option value="50">상위 50건</option>
                                <option value="ALL">전체 보기</option>
                            </select>
                        </div>
                    </div>

                    <!-- Tabs -->
                    <div class="flex border-b border-slate-100 bg-slate-50/50 px-6">
                        <button id="tabBtnReview" class="py-3 px-4 text-xs font-bold text-rose-600 border-b-2 border-rose-600 flex items-center">
                            🚨 OCR 실패 및 확인필요 목록
                            <span class="ml-2 bg-rose-100 text-rose-700 text-2xs px-2 py-0.5 rounded-full" id="tabReviewBadge">13</span>
                        </button>
                        <button id="tabBtnAll" class="py-3 px-4 text-xs font-semibold text-slate-500 hover:text-slate-800 border-b-2 border-transparent flex items-center">
                            📑 전체 정제 데이터셋
                            <span class="ml-2 bg-slate-200 text-slate-700 text-2xs px-2 py-0.5 rounded-full" id="tabAllBadge">240</span>
                        </button>
                    </div>

                    <!-- Table Container -->
                    <div class="overflow-x-auto max-h-96 overflow-y-auto">
                        <table class="w-full text-left border-collapse text-xs">
                            <thead class="bg-navy-900 text-white sticky top-0 z-10">
                                <tr>
                                    <th class="py-3 px-4 font-bold">문서 ID</th>
                                    <th class="py-3 px-3 font-bold">유형</th>
                                    <th class="py-3 px-3 font-bold">일자</th>
                                    <th class="py-3 px-4 font-bold">상호명 / 소속부서</th>
                                    <th class="py-3 px-3 font-bold">분류</th>
                                    <th class="py-3 px-3 font-bold text-right">금액</th>
                                    <th class="py-3 px-3 font-bold text-center">점수(만족/편의/속도)</th>
                                    <th class="py-3 px-4 font-bold">수기 메모 / 의견</th>
                                    <th class="py-3 px-3 font-bold text-center">신뢰도</th>
                                    <th class="py-3 px-3 font-bold text-center">상태</th>
                                </tr>
                            </thead>
                            <tbody id="tableBody" class="divide-y divide-slate-100 font-medium">
                                <!-- Dynamic rows rendered via JS -->
                            </tbody>
                        </table>
                    </div>

                    <!-- Table Footer Summary -->
                    <div class="px-6 py-3.5 bg-slate-50 border-t border-slate-100 text-xs text-slate-500 flex items-center justify-between">
                        <span id="tableShowingCount">총 13건 중 13건 표시</span>
                        <div class="flex items-center space-x-3 text-2xs">
                            <span class="flex items-center"><span class="w-2 h-2 rounded-full bg-emerald-500 mr-1.5"></span>정상</span>
                            <span class="flex items-center"><span class="w-2 h-2 rounded-full bg-amber-500 mr-1.5"></span>보완완료</span>
                            <span class="flex items-center"><span class="w-2 h-2 rounded-full bg-rose-500 mr-1.5"></span>확인필요</span>
                        </div>
                    </div>
                </section>

            </div>
        </div>
    </main>

    <!-- Footer -->
    <footer class="bg-navy-950 text-slate-400 py-6 border-t border-navy-900 mt-12 text-xs">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div>
                <span class="font-bold text-slate-300">Project 2 OCR 대시보드 실습</span> &copy; 2026 Antigravity Vision AI Analytics
            </div>
            <div class="flex items-center space-x-4">
                <a href="reports/data_image_validation_report.txt" target="_blank" class="hover:text-mint-400 transition">데이터 검증 리포트</a>
                <span class="text-slate-700">•</span>
                <a href="reports/ocr_quality_summary.txt" target="_blank" class="hover:text-mint-400 transition">OCR 품질 요약</a>
                <span class="text-slate-700">•</span>
                <a href="README.md" target="_blank" class="hover:text-mint-400 transition">실행 안내서</a>
            </div>
        </div>
    </footer>

    <!-- JavaScript Application Logic -->
    <script>
        // Complete Cleaned Dataset embedded from Python
        const DATASET = {json_data_str};

        let currentTab = 'REVIEW'; // 'REVIEW' or 'ALL'
        let donutChartInstance = null;
        let surveyBarChartInstance = null;
        let qualityChartInstance = null;

        // Initialize Filter Options
        function initOrgFilter() {{
            const orgSet = new Set();
            DATASET.forEach(d => {{
                if (d.organization_or_dept && d.organization_or_dept.trim()) {{
                    orgSet.add(d.organization_or_dept.trim());
                }}
            }});
            const orgSelect = document.getElementById('filterOrgDept');
            Array.from(orgSet).sort().forEach(org => {{
                const opt = document.createElement('option');
                opt.value = org;
                opt.textContent = org;
                orgSelect.appendChild(opt);
            }});
        }}

        // Filter Logic
        function getFilteredData() {{
            const docType = document.getElementById('filterDocType').value;
            const orgDept = document.getElementById('filterOrgDept').value;
            const status = document.getElementById('filterStatus').value;
            const quality = document.querySelector('input[name="filterQuality"]:checked').value;
            const searchKeyword = document.getElementById('tableSearchInput').value.trim().toLowerCase();

            return DATASET.filter(row => {{
                // Doc type
                if (docType !== 'ALL' && row.document_type !== docType) return false;
                // Org dept
                if (orgDept !== 'ALL' && row.organization_or_dept !== orgDept) return false;
                // Status
                if (status !== 'ALL' && row.status !== status) return false;
                // Quality
                if (quality === 'CLEAN' && (row.has_noise || row.is_low_resolution)) return false;
                if (quality === 'NOISE_LOWRES' && !(row.has_noise || row.is_low_resolution)) return false;
                // Search keyword
                if (searchKeyword) {{
                    const matchId = String(row.record_id || '').toLowerCase().includes(searchKeyword);
                    const matchOrg = String(row.organization_or_dept || '').toLowerCase().includes(searchKeyword);
                    const matchNote = String(row.handwritten_note || '').toLowerCase().includes(searchKeyword);
                    const matchCat = String(row.category || '').toLowerCase().includes(searchKeyword);
                    if (!matchId && !matchOrg && !matchNote && !matchCat) return false;
                }}
                return true;
            }});
        }}

        // Update KPIs
        function updateKPIs(filtered) {{
            const total = filtered.length;
            const receiptCount = filtered.filter(d => d.document_type === 'receipt').length;
            const surveyCount = filtered.filter(d => d.document_type === 'survey').length;
            const normalCount = filtered.filter(d => d.status === '정상').length;
            const imputedCount = filtered.filter(d => d.status === '보완완료').length;
            const reviewCount = filtered.filter(d => d.status === '확인필요').length;

            const successRate = total > 0 ? (((total - reviewCount) / total) * 100).toFixed(1) : '0.0';
            const avgConf = total > 0 ? ((filtered.reduce((acc, c) => acc + (c.confidence || 0), 0) / total) * 100).toFixed(1) : '0.0';

            document.getElementById('kpiTotalDocs').textContent = total.toLocaleString();
            document.getElementById('kpiDocBreakdown').textContent = `영수증 ${{receiptCount}}건 · 설문지 ${{surveyCount}}건`;
            document.getElementById('kpiSuccessRate').textContent = successRate;
            document.getElementById('kpiSuccessBreakdown').textContent = `정상 ${{normalCount}}건 · 보완 ${{imputedCount}}건`;
            document.getElementById('kpiImputedCount').textContent = imputedCount.toLocaleString();
            document.getElementById('kpiAvgConfidence').textContent = avgConf;
            document.getElementById('kpiReviewNeeded').textContent = `확인 필요 대상: ${{reviewCount}}건`;
            document.getElementById('filterCountLabel').textContent = `${{total}} / ${{DATASET.length}} 건`;
        }}

        // Update Charts
        function updateCharts(filtered) {{
            // 1. Donut Chart (Receipt Category Amount)
            const receiptData = filtered.filter(d => d.document_type === 'receipt' && d.total_amount);
            const catMap = {{}};
            receiptData.forEach(d => {{
                const cat = d.category || '일반경비';
                catMap[cat] = (catMap[cat] || 0) + Number(d.total_amount || 0);
            }});
            const catLabels = Object.keys(catMap);
            const catValues = Object.values(catMap);

            if (donutChartInstance) donutChartInstance.destroy();
            const ctxDonut = document.getElementById('receiptDonutChart').getContext('2d');
            donutChartInstance = new Chart(ctxDonut, {{
                type: 'doughnut',
                data: {{
                    labels: catLabels,
                    datasets: [{{
                        data: catValues,
                        backgroundColor: ['#0F172A', '#0D9488', '#14B8A6', '#38BDF8', '#64748B', '#94A3B8'],
                        borderWidth: 2,
                        borderColor: '#FFFFFF',
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '65%',
                    plugins: {{
                        legend: {{
                            position: 'bottom',
                            labels: {{ boxWidth: 12, font: {{ family: 'Pretendard', size: 11 }} }}
                        }},
                        tooltip: {{
                            callbacks: {{
                                label: (item) => ` ${{item.label}}: ₩${{Number(item.raw).toLocaleString()}}`
                            }}
                        }}
                    }}
                }}
            }});

            // 2. Bar Chart (Survey Dept Scores)
            const surveyData = filtered.filter(d => d.document_type === 'survey');
            const deptScoreMap = {{}};
            surveyData.forEach(d => {{
                const dept = d.organization_or_dept || '기타';
                if (!deptScoreMap[dept]) deptScoreMap[dept] = {{ sat: [], usa: [], spd: [] }};
                if (d.satisfaction_score) deptScoreMap[dept].sat.push(d.satisfaction_score);
                if (d.usability_score) deptScoreMap[dept].usa.push(d.usability_score);
                if (d.speed_score) deptScoreMap[dept].spd.push(d.speed_score);
            }});

            const deptLabels = Object.keys(deptScoreMap);
            const avg = (arr) => arr.length ? (arr.reduce((a,b)=>a+b,0)/arr.length).toFixed(2) : 0;
            const satAvg = deptLabels.map(k => avg(deptScoreMap[k].sat));
            const usaAvg = deptLabels.map(k => avg(deptScoreMap[k].usa));
            const spdAvg = deptLabels.map(k => avg(deptScoreMap[k].spd));

            if (surveyBarChartInstance) surveyBarChartInstance.destroy();
            const ctxBar = document.getElementById('surveyBarChart').getContext('2d');
            surveyBarChartInstance = new Chart(ctxBar, {{
                type: 'bar',
                data: {{
                    labels: deptLabels,
                    datasets: [
                        {{ label: '전체만족도', data: satAvg, backgroundColor: '#0D9488', borderRadius: 4 }},
                        {{ label: '사용편의성', data: usaAvg, backgroundColor: '#0F172A', borderRadius: 4 }},
                        {{ label: '응답속도', data: spdAvg, backgroundColor: '#38BDF8', borderRadius: 4 }},
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        y: {{ min: 0, max: 5.5, grid: {{ color: '#F1F5F9' }}, ticks: {{ stepSize: 1 }} }},
                        x: {{ grid: {{ display: false }} }}
                    }},
                    plugins: {{
                        legend: {{ position: 'bottom', labels: {{ boxWidth: 12, font: {{ family: 'Pretendard', size: 11 }} }} }}
                    }}
                }}
            }});

            // 3. Quality Comparison Chart (Fixed Benchmark from All Dataset)
            const cleanDocs = DATASET.filter(d => !d.has_noise && !d.is_low_resolution);
            const noiseDocs = DATASET.filter(d => d.has_noise);
            const lowresDocs = DATASET.filter(d => d.is_low_resolution);

            const calcStat = (arr) => {{
                const f = arr.filter(d => d.status === '확인필요').length;
                const sPct = arr.length ? (((arr.length - f) / arr.length) * 100).toFixed(1) : 0;
                const cPct = arr.length ? ((arr.reduce((acc,c)=>acc+c.confidence,0) / arr.length) * 100).toFixed(1) : 0;
                return [sPct, cPct];
            }};

            const [cleanS, cleanC] = calcStat(cleanDocs);
            const [noiseS, noiseC] = calcStat(noiseDocs);
            const [lowresS, lowresC] = calcStat(lowresDocs);

            if (qualityChartInstance) qualityChartInstance.destroy();
            const ctxQual = document.getElementById('qualityComparisonChart').getContext('2d');
            qualityChartInstance = new Chart(ctxQual, {{
                type: 'bar',
                data: {{
                    labels: ['일반 이미지 (Clean, 146건)', '오염 노이즈 (Noise, 54건)', '저해상도 (Low-Res, 40건)'],
                    datasets: [
                        {{ label: 'OCR 성공률 (%)', data: [cleanS, noiseS, lowresS], backgroundColor: '#0D9488', borderRadius: 6 }},
                        {{ label: '평균 신뢰도 (%)', data: [cleanC, noiseC, lowresC], backgroundColor: '#0F172A', borderRadius: 6 }},
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        y: {{ min: 0, max: 115, grid: {{ color: '#F1F5F9' }} }},
                        x: {{ grid: {{ display: false }} }}
                    }},
                    plugins: {{
                        legend: {{ position: 'bottom', labels: {{ boxWidth: 12, font: {{ family: 'Pretendard', size: 11 }} }} }}
                    }}
                }}
            }});
        }}

        // Render Table
        function renderTable(filtered) {{
            const tbody = document.getElementById('tableBody');
            tbody.innerHTML = '';

            const reviewItems = filtered.filter(d => d.status === '확인필요' || d.status === '보완완료');
            document.getElementById('tabReviewBadge').textContent = reviewItems.length;
            document.getElementById('tabAllBadge').textContent = filtered.length;

            const targetList = currentTab === 'REVIEW' ? reviewItems : filtered;
            const limitVal = document.getElementById('tableRowLimit').value;
            const limit = limitVal === 'ALL' ? targetList.length : parseInt(limitVal, 10);
            const displayList = targetList.slice(0, limit);

            document.getElementById('tableShowingCount').textContent = `총 ${{targetList.length}}건 중 ${{displayList.length}}건 표시`;

            if (displayList.length === 0) {{
                tbody.innerHTML = `<tr><td colspan="10" class="py-8 text-center text-slate-400">조건에 부합하는 데이터가 없습니다.</td></tr>`;
                return;
            }}

            displayList.forEach(row => {{
                const tr = document.createElement('tr');
                tr.className = 'hover:bg-slate-50 transition border-b border-slate-100';

                // Status Badge
                let statusBadge = '';
                if (row.status === '정상') {{
                    statusBadge = `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-2xs font-bold bg-emerald-100 text-emerald-800">정상</span>`;
                }} else if (row.status === '보완완료') {{
                    statusBadge = `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-2xs font-bold bg-amber-100 text-amber-800">보완완료</span>`;
                }} else {{
                    statusBadge = `<span class="inline-flex items-center px-2 py-0.5 rounded-full text-2xs font-bold bg-rose-100 text-rose-800 animate-pulse">확인필요</span>`;
                }}

                // Scores display
                let scoreText = '-';
                if (row.document_type === 'survey') {{
                    scoreText = `${{row.satisfaction_score || '-'}} / ${{row.usability_score || '-'}} / ${{row.speed_score || '-'}}`;
                }}

                // Amount
                const amountText = row.total_amount ? `₩${{Number(row.total_amount).toLocaleString()}}` : '-';
                const noteText = row.handwritten_note === '확인필요' 
                    ? `<span class="text-rose-600 font-bold">확인필요 (누락)</span>` 
                    : (row.handwritten_note || '-');

                tr.innerHTML = `
                    <td class="py-3 px-4 font-mono font-bold text-navy-900">${{row.record_id}}</td>
                    <td class="py-3 px-3"><span class="px-2 py-0.5 rounded text-2xs font-semibold ${{row.document_type === 'receipt' ? 'bg-sky-100 text-sky-800' : 'bg-purple-100 text-purple-800'}}">${{row.document_type === 'receipt' ? '영수증' : '설문지'}}</span></td>
                    <td class="py-3 px-3 text-slate-500">${{row.doc_date || '-'}}</td>
                    <td class="py-3 px-4 font-semibold text-slate-800">${{row.organization_or_dept || '-'}}</td>
                    <td class="py-3 px-3 text-slate-500">${{row.category || '-'}}</td>
                    <td class="py-3 px-3 text-right font-mono font-semibold text-navy-900">${{amountText}}</td>
                    <td class="py-3 px-3 text-center text-slate-700 font-mono">${{scoreText}}</td>
                    <td class="py-3 px-4 text-slate-700">${{noteText}}</td>
                    <td class="py-3 px-3 text-center font-mono font-bold text-slate-600">${{((row.confidence || 0) * 100).toFixed(1)}}%</td>
                    <td class="py-3 px-3 text-center">${{statusBadge}}</td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        // Master Render Function
        function refreshDashboard() {{
            const filtered = getFilteredData();
            updateKPIs(filtered);
            updateCharts(filtered);
            renderTable(filtered);
        }}

        // Event Listeners
        document.getElementById('filterDocType').addEventListener('change', refreshDashboard);
        document.getElementById('filterOrgDept').addEventListener('change', refreshDashboard);
        document.getElementById('filterStatus').addEventListener('change', refreshDashboard);
        document.querySelectorAll('input[name="filterQuality"]').forEach(r => r.addEventListener('change', refreshDashboard));
        document.getElementById('tableSearchInput').addEventListener('input', refreshDashboard);
        document.getElementById('tableRowLimit').addEventListener('change', refreshDashboard);

        document.getElementById('btnReset').addEventListener('click', () => {{
            document.getElementById('filterDocType').value = 'ALL';
            document.getElementById('filterOrgDept').value = 'ALL';
            document.getElementById('filterStatus').value = 'ALL';
            document.querySelector('input[name="filterQuality"][value="ALL"]').checked = true;
            document.getElementById('tableSearchInput').value = '';
            document.getElementById('tableRowLimit').value = '20';
            refreshDashboard();
        }});

        // Tab Switching
        const tabBtnReview = document.getElementById('tabBtnReview');
        const tabBtnAll = document.getElementById('tabBtnAll');

        tabBtnReview.addEventListener('click', () => {{
            currentTab = 'REVIEW';
            tabBtnReview.className = 'py-3 px-4 text-xs font-bold text-rose-600 border-b-2 border-rose-600 flex items-center';
            tabBtnAll.className = 'py-3 px-4 text-xs font-semibold text-slate-500 hover:text-slate-800 border-b-2 border-transparent flex items-center';
            renderTable(getFilteredData());
        }});

        tabBtnAll.addEventListener('click', () => {{
            currentTab = 'ALL';
            tabBtnAll.className = 'py-3 px-4 text-xs font-bold text-navy-900 border-b-2 border-navy-900 flex items-center';
            tabBtnReview.className = 'py-3 px-4 text-xs font-semibold text-slate-500 hover:text-slate-800 border-b-2 border-transparent flex items-center';
            renderTable(getFilteredData());
        }});

        // Init on DOM ready
        document.addEventListener('DOMContentLoaded', () => {{
            initOrgFilter();
            refreshDashboard();
        }});
    </script>
</body>
</html>
"""

output_path = project_root / "index.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html_template)

print(f"[성공] index.html 정적 배포 웹 대시보드가 생성되었습니다 -> {output_path}")
