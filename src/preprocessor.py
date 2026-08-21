"""
이미지 전처리 모듈 (OpenCV 기반)
저해상도 및 오염 노이즈가 포함된 영수증/설문지 이미지를 개선하기 위한 4단계 전처리 파이프라인
1. Grayscale 변환 (cv2.cvtColor)
2. 대비 향상 (CLAHE: Contrast Limited Adaptive Histogram Equalization)
3. 노이즈 제거 (cv2.bilateralFilter & Gaussian Blur)
4. Threshold (Adaptive Threshold / Otsu Binarization)
결과물: data/ocr/preprocessed_images/ 에 저장
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
import cv2
import numpy as np


class ImagePreprocessor:
    def __init__(
        self,
        output_dir: Union[str, Path] = "data/ocr/preprocessed_images",
        clip_limit: float = 2.5,
        tile_grid_size: Tuple[int, int] = (8, 8),
    ) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        # 1. CLAHE 객체 생성 (대비 향상)
        self.clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)

    def preprocess_image(
        self,
        image_path: Union[str, Path],
        save_output: bool = True,
        suffix: str = "_preprocessed.jpg",
    ) -> Tuple[np.ndarray, Path]:
        """
        단일 이미지에 대해 4단계 전처리 적용:
        [1] Grayscale 변환 -> [2] CLAHE 대비 향상 -> [3] Bilateral 노이즈 제거 -> [4] Adaptive Threshold 이진화
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"이미지 파일을 찾을 수 없습니다: {path}")

        # 한글 경로 및 특수문자 호환을 위한 imdecode
        img_array = np.fromfile(str(path), dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

        if img is None:
            raise ValueError(f"이미지를 정상적으로 읽을 수 없습니다: {path}")

        # [단계 1] Grayscale 변환
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # [단계 2] 대비 향상 (CLAHE: 국소 적응형 히스토그램 평활화)
        enhanced = self.clahe.apply(gray)

        # [단계 3] 노이즈 제거 (양방향 필터: 글자 경계선은 보존하며 배경 잡티 제거)
        denoised = cv2.bilateralFilter(enhanced, d=7, sigmaColor=50, sigmaSpace=50)

        # [단계 4] Threshold 이진화 (적응형 가우시안 Thresholding 적용)
        # OCR 가독성을 위해 노이즈가 제거된 그레이스케일과 선명화된 이진 이미지를 최적 블렌딩
        thresh = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            blockSize=15,
            C=4,
        )
        
        # 글자 시인성을 극대화하기 위해 denoised와 thresh를 7:3으로 블렌딩
        blended = cv2.addWeighted(denoised, 0.7, thresh, 0.3, 0)

        # 출력 파일 저장
        output_file_path = self.output_dir / f"{path.stem}{suffix}"
        if save_output:
            is_success, buffer = cv2.imencode(".jpg", blended, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
            if is_success:
                with open(output_file_path, "wb") as f:
                    f.write(buffer)

        return blended, output_file_path

    def process_all_images(
        self,
        image_list: List[Union[str, Path]],
    ) -> Dict[str, str]:
        """주어진 이미지 파일 목록 전체에 대해 일괄 전처리 수행"""
        mapping: Dict[str, str] = {}
        for img_path in image_list:
            p = Path(img_path)
            _, out_p = self.preprocess_image(p)
            rel_in = str(p).replace("\\", "/")
            rel_out = str(out_p).replace("\\", "/")
            mapping[rel_in] = rel_out
        return mapping
