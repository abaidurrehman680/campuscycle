"""Build the CampusCycle final presentation from saved figures and metrics."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "docs" / "figures"
SCREENSHOTS = ROOT / "docs" / "screenshots"
OUT_PATH = ROOT / "docs" / "CampusCycle_Final_Presentation.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

BG = RGBColor(0xF4, 0xF7, 0xFB)
INK = RGBColor(0x1B, 0x28, 0x38)
MUTED = RGBColor(0x5B, 0x6B, 0x7C)
PRIMARY = RGBColor(0x0F, 0x4C, 0x5C)
ACCENT = RGBColor(0xC9, 0x8A, 0x12)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xFF, 0xFF, 0xFF)


def set_run(run, text, size, color, bold=False, font="Calibri"):
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = font


def add_text_box(slide, left, top, width, height, text, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    set_run(p.add_run(), text, size, color, bold)
    return box


def add_bullets(slide, left, top, width, height, items, size=18, color=INK, spacing=8):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.level = 0
        p.space_after = Pt(spacing)
        set_run(p.add_run(), item, size, color, False)
    return box


def paint_background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PRIMARY
    bar.line.fill.background()


def add_footer(slide, number, total):
    add_text_box(
        slide,
        Inches(0.5),
        Inches(7.12),
        Inches(10.5),
        Inches(0.28),
        "Introduction to Data Science  ·  CampusCycle",
        size=12,
        color=MUTED,
    )
    add_text_box(
        slide,
        Inches(11.4),
        Inches(7.12),
        Inches(1.4),
        Inches(0.28),
        f"{number} / {total}",
        size=12,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_title(slide, title, subtitle=None):
    add_text_box(slide, Inches(0.55), Inches(0.32), Inches(12.2), Inches(0.5), title, size=30, color=PRIMARY, bold=True)
    if subtitle:
        add_text_box(slide, Inches(0.55), Inches(0.84), Inches(12.2), Inches(0.4), subtitle, size=16, color=MUTED)


def add_picture_if_exists(slide, path: Path, left, top, width, height):
    if path.exists():
        slide.shapes.add_picture(str(path), left, top, width=width, height=height)


def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    slides = []

    # 1 Title
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_text_box(s, Inches(0.7), Inches(1.8), Inches(12), Inches(0.4), "INTRODUCTION TO DATA SCIENCE", 16, ACCENT, True)
    add_text_box(s, Inches(0.7), Inches(2.25), Inches(12), Inches(1.1), "CampusCycle", 48, PRIMARY, True)
    add_text_box(s, Inches(0.7), Inches(3.35), Inches(12), Inches(0.5), "Smart Bicycle Demand Intelligence", 24, INK)
    add_text_box(
        s,
        Inches(0.7),
        Inches(4.15),
        Inches(11.5),
        Inches(1.2),
        "Hourly Capital Bikeshare demand, Linear Regression estimates, and a cited mobility assistant.\nCreated by Abaid ur Rehman  ·  Instructor: Dr. Muhammad Nadeem Majeed",
        18,
        MUTED,
    )
    slides.append(s)

    # 2 Problem
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Problem and goal", "Operators need to see when demand rises and why.")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.6),
        Inches(12),
        Inches(4.8),
        [
            "Bike-share demand changes with hour, weather, season, holidays, and working days.",
            "A notebook alone does not let a user filter live KPIs, inspect records, or test a scenario.",
            "The course requires an end-to-end app: cleaning, EDA, dashboard, model, RAG, Docker, and deployment.",
            "CampusCycle answers three questions: what happened, what a historical scenario would estimate, and what public mobility documents say.",
        ],
        size=20,
        spacing=14,
    )
    slides.append(s)

    # 3 Dataset
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Dataset", "Complete hourly file from the Kaggle Bike Sharing Demand family.")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.55),
        Inches(12),
        Inches(5),
        [
            "Source used: UCI Bike Sharing hour.csv, Capital Bikeshare, 2011-01-01 to 2012-12-31.",
            "17,379 hourly rows. Target: cnt, the total rentals in that hour.",
            "Kaggle train.csv is the same family, but it covers only part of each month, so the complete UCI hourly file is used.",
            "casual + registered = cnt, so those two columns are used only in EDA, never as model inputs.",
            "UCI: archive.ics.uci.edu/dataset/275/bike+sharing+dataset",
            "Kaggle: kaggle.com/c/bike-sharing-demand",
        ],
        size=20,
        spacing=12,
    )
    slides.append(s)

    # 4 Cleaning
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Cleaning decisions", "Every unusual value was checked against the dates and documented.")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.55),
        Inches(12),
        Inches(5),
        [
            "No missing values in the hourly file. Duplicate timestamps were checked and removed if present.",
            "Season code 1 is labeled Winter because January records use season 1.",
            "windspeed = 0 is kept as calm weather (2,180 rows), not treated as missing.",
            "hum = 0 is kept and flagged (22 rows) instead of silently dropping records.",
            "Created hour, weekday, month, year, season_name, weather_name, and is_weekend for analysis and the dashboard.",
        ],
        size=20,
        spacing=12,
    )
    slides.append(s)

    # 5 EDA findings
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "EDA findings", "15 Matplotlib/Seaborn charts are saved in docs/figures.")
    add_bullets(
        s,
        Inches(0.55),
        Inches(1.45),
        Inches(6.1),
        Inches(5.2),
        [
            "Rental counts are right-skewed, with a long high-demand tail.",
            "Working days peak near 08:00 and 17:00. Weekends are flatter and later.",
            "Summer has the highest average demand; winter is lowest.",
            "Clear weather is stronger than rain or snow.",
            "Temperature is positively related to rentals; humidity is negatively related.",
            "Registered riders dominate commute peaks.",
        ],
        size=18,
        spacing=10,
    )
    add_picture_if_exists(s, FIGURES / "03_hourly_demand.png", Inches(6.8), Inches(1.5), Inches(5.9), Inches(4.6))
    slides.append(s)

    # 6 More EDA
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Weather, season, and hour-day pattern")
    add_picture_if_exists(s, FIGURES / "05_season.png", Inches(0.45), Inches(1.4), Inches(4.0), Inches(5.2))
    add_picture_if_exists(s, FIGURES / "06_weather.png", Inches(4.6), Inches(1.4), Inches(4.0), Inches(5.2))
    add_picture_if_exists(s, FIGURES / "09_heatmap.png", Inches(8.75), Inches(1.4), Inches(4.1), Inches(5.2))
    slides.append(s)

    # 7 Model
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Machine learning", "Linear Regression is the required interpretable model.")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.5),
        Inches(12),
        Inches(5.2),
        [
            "Baseline: training-set mean demand by hour and working day.",
            "Required model: Linear Regression with one-hot encoding for hour, month, weekday, season, and weather.",
            "Comparison only: Random Forest, and a log1p Linear Regression variant.",
            "Split: chronological 80/20. Future hours are not used to train on the past.",
            "Metrics are reported on the original count scale: MAE, RMSE, and R².",
            "Predictions are clipped so the app never returns a negative rental count.",
        ],
        size=20,
        spacing=12,
    )
    slides.append(s)

    # 8 Results
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Holdout results", "Linear Regression beats the baseline, but commute peaks still underfit.")
    add_bullets(
        s,
        Inches(0.55),
        Inches(1.45),
        Inches(6.0),
        Inches(5.2),
        [
            "Baseline MAE 101.55, R² 0.568",
            "Linear Regression MAE 98.69, RMSE 133.82, R² 0.632",
            "Log1p Linear Regression MAE 80.38, R² 0.717",
            "Random Forest MAE 66.48, R² 0.806 (comparison only)",
            "Largest LR errors sit in morning and evening commute hours.",
            "The served app uses Linear Regression, as required.",
        ],
        size=18,
        spacing=10,
    )
    add_picture_if_exists(s, FIGURES / "ml_actual_vs_pred.png", Inches(6.7), Inches(1.45), Inches(6.0), Inches(2.5))
    add_picture_if_exists(s, FIGURES / "ml_error_by_hour.png", Inches(6.7), Inches(4.05), Inches(6.0), Inches(2.5))
    slides.append(s)

    # 9 App
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "React + FastAPI application", "Every KPI is calculated by the backend from the cleaned dataset.")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.5),
        Inches(12),
        Inches(5.2),
        [
            "Overview: total rentals, averages, peak hour, date coverage, and live filters.",
            "Explore: searchable records, data definitions, and CSV export.",
            "Insights and analytics: weekday, weather, holiday, monthly, temperature, and heatmap charts.",
            "Predictions: date/time and weather form, metrics, and model limitations.",
            "Scenario: compare two cases side by side, labeled as a model estimate.",
            "AI Assistant and About pages cover cited questions, cleaning, and methodology.",
            "All modules are live on the polished Vercel site, with a footer credit on every page.",
        ],
        size=20,
        spacing=12,
    )
    slides.append(s)

    # 10 Screenshots if present
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Dashboard screenshots")
    add_picture_if_exists(s, SCREENSHOTS / "overview.png", Inches(0.4), Inches(1.4), Inches(6.2), Inches(5.3))
    add_picture_if_exists(s, SCREENSHOTS / "predict.png", Inches(6.75), Inches(1.4), Inches(6.2), Inches(5.3))
    slides.append(s)

    # 11 RAG
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "RAG assistant", "Knowledge questions retrieve documents. Dataset totals come from analytics.")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.5),
        Inches(12),
        Inches(5.2),
        [
            "LangChain loads markdown documents, splits them, embeds them, and stores them in FAISS.",
            "LangGraph routes: classify → analytics or retrieve → evidence check → answer.",
            "A question such as “How many total rentals are in 2012?” is answered by analytics functions.",
            "Knowledge answers are full English responses with source titles and snippets.",
            "Public sources include UCI, Kaggle, Capital Bikeshare, NACTO, and ITDP notes.",
            "The live assistant uses the Grok Build API through xAI (XAI_API_KEY) with model grok-4.7.",
        ],
        size=20,
        spacing=12,
    )
    slides.append(s)

    # 12 Limits
    s = prs.slides.add_slide(blank)
    paint_background(s)
    add_title(s, "Limits and viva points")
    add_bullets(
        s,
        Inches(0.7),
        Inches(1.5),
        Inches(12),
        Inches(5.2),
        [
            "This is historical 2011-2012 citywide demand, not live station inventory.",
            "Linear Regression cannot follow every nonlinear commute spike.",
            "Scenario values are model estimates, not an operations forecast.",
            "The live app is hosted on Vercel. Render is not used.",
            "Live dashboard: https://campuscycle-ui.vercel.app",
            "Live API: https://campuscycle-api.vercel.app",
            "Created by Abaid ur Rehman. Be ready to explain leakage, chronological splitting, season labels, and RAG citations.",
        ],
        size=20,
        spacing=12,
    )
    slides.append(s)

    total = len(slides)
    for i, slide in enumerate(slides, start=1):
        add_footer(slide, i, total)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PATH)
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    build()
