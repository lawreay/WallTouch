"""In-app project information, credits, licence, and terms pages."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class InformationPage:
    """Static content for one informational page."""

    title: str
    paragraphs: tuple[str, ...]


INFO_PAGES = (
    InformationPage(
        title="ABOUT & CREDITS",
        paragraphs=(
            (
                "WallTouch turns an ordinary projector into an interactive surface. "
                "It uses a webcam to track a hand and translate fingertip movement "
                "into Windows pointer movement and deliberate gestures."
            ),
            "PROJECT: WallTouch | VERSION: 0.1.0 | STATUS: Experimental open-source software",
            "SOURCE CODE: github.com/lawreay/WallTouch",
            "CORE TECHNOLOGY: Python, OpenCV, MediaPipe Tasks, and NumPy.",
            "DEVELOPMENT TOOLS: pytest and Ruff.",
            (
                "THIRD-PARTY CREDIT: Google provides MediaPipe Tasks and the "
                "hand-landmarker model. OpenCV, NumPy, Python, pytest, and Ruff "
                "retain their respective names, ownership, and licence terms."
            ),
            (
                "WallTouch is developed by its contributors. See the repository "
                "history for individual source contributions."
            ),
        ),
    ),
    InformationPage(
        title="LICENCE & COPYRIGHT",
        paragraphs=(
            "WallTouch source code and project documentation are provided under the MIT License.",
            "COPYRIGHT: Copyright (c) 2026 WallTouch contributors.",
            (
                "You may use, copy, modify, merge, publish, distribute, sublicense, "
                "and sell copies of the WallTouch software, subject to the MIT "
                "License conditions."
            ),
            (
                "The copyright and permission notice must be included in copies "
                "or substantial portions of the software."
            ),
            (
                "THE SOFTWARE IS PROVIDED AS IS, WITHOUT WARRANTY OF ANY KIND. "
                "The full licence text is in the repository LICENSE file."
            ),
            (
                "The MIT licence for WallTouch does not relicense Python packages, "
                "MediaPipe, the downloaded hand-landmarker model, or other "
                "third-party materials. Their own licences and terms apply."
            ),
        ),
    ),
    InformationPage(
        title="TERMS & CONDITIONS",
        paragraphs=(
            (
                "WallTouch is experimental software supplied for evaluation and "
                "general-purpose interaction. It is not certified for safety-critical, "
                "medical, industrial, or other high-risk control."
            ),
            (
                "You are responsible for deciding whether the software is suitable "
                "for your environment, protecting people and property, and complying "
                "with applicable laws and third-party terms."
            ),
            (
                "Pointer movement and pinch clicks can control the active Windows "
                "desktop. Activate them deliberately, keep the stop controls available, "
                "and stop use if tracking or input behaves unexpectedly."
            ),
            (
                "WallTouch processes camera frames locally and does not record or "
                "upload them. MediaPipe Tasks separately sends performance and "
                "API-usage metrics to Google. Review the MediaPipe Tasks Privacy "
                "Notice before use."
            ),
            (
                "No promise is made that tracking, calibration, latency, or input "
                "will be accurate, uninterrupted, or error-free. Use is at your own "
                "risk, subject to rights that cannot legally be excluded."
            ),
            (
                "WallTouch source code and project documentation are licensed "
                "under MIT. Third-party components remain governed by their own "
                "licences and terms."
            ),
            (
                "These pages are an informational project notice, not a click-through "
                "acceptance or a substitute for legal advice. The repository may "
                "update these terms as the project changes."
            ),
        ),
    ),
)


def draw_information_panel(image: np.ndarray, page_index: int) -> np.ndarray:
    """Draw a readable, non-interactive information panel over a preview image."""
    if image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Information panel requires a three-channel BGR image.")

    page = INFO_PAGES[min(max(int(page_index), 0), len(INFO_PAGES) - 1)]
    rendered = image.copy()
    height, width = rendered.shape[:2]

    shade = np.zeros_like(rendered)
    rendered = cv2.addWeighted(rendered, 0.32, shade, 0.68, 0)

    panel_width = max(1, min(width - 24, 980))
    panel_height = max(1, min(height - 24, 680))
    left = (width - panel_width) // 2
    top = (height - panel_height) // 2
    right = left + panel_width
    bottom = top + panel_height

    cv2.rectangle(rendered, (left, top), (right, bottom), (29, 31, 34), -1)
    cv2.rectangle(rendered, (left, top), (right, bottom), (105, 112, 120), 1)

    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = max(0.32, min(0.48, panel_width / 1900))
    title_scale = scale * 1.25
    text_color = (230, 233, 236)
    muted_color = (155, 166, 176)
    accent_color = (0, 180, 240)
    line_height = max(17, int(scale * 43))
    text_left = left + 24
    text_right = right - 24

    cv2.putText(
        rendered, page.title, (text_left, top + 42), font, title_scale,
        text_color, 2, cv2.LINE_AA,
    )
    cv2.putText(
        rendered, "1 ABOUT   2 LICENCE   3 TERMS", (text_left, top + 72),
        font, scale * 0.78, accent_color, 1, cv2.LINE_AA,
    )
    cv2.line(
        rendered, (text_left, top + 88), (text_right, top + 88),
        (75, 82, 90), 1, cv2.LINE_AA,
    )

    baseline = top + 118
    max_text_width = panel_width - 48
    for paragraph in page.paragraphs:
        words = paragraph.split()
        current = ""
        lines: list[str] = []
        for word in words:
            candidate = f"{current} {word}".strip()
            text_width = cv2.getTextSize(candidate, font, scale, 1)[0][0]
            if current and text_width > max_text_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)

        for line in lines:
            if baseline > bottom - 46:
                break
            cv2.putText(
                rendered, line, (text_left, baseline), font, scale,
                text_color, 1, cv2.LINE_AA,
            )
            baseline += line_height
        baseline += max(4, line_height // 3)
        if baseline > bottom - 46:
            break

    footer = "I OR ESC: CLOSE"
    footer_size = cv2.getTextSize(footer, font, scale * 0.82, 1)[0][0]
    cv2.putText(
        rendered, footer, (right - footer_size - 24, bottom - 18),
        font, scale * 0.82, muted_color, 1, cv2.LINE_AA,
    )
    return rendered
