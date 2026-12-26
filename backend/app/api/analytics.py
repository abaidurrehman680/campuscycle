from __future__ import annotations

import io
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from app.services.data import apply_filters, compute_kpis, get_filter_options, load_rides

router = APIRouter(prefix="/api", tags=["analytics"])


def _filtered(
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
    q: Optional[str] = None,
):
    return apply_filters(
        load_rides(),
        season=season,
        weather=weather,
        workingday=workingday,
        year=year,
        date_from=date_from,
        date_to=date_to,
        hour=hour,
        holiday=holiday,
        q=q,
    )


@router.get("/health")
def health():
    return {"status": "ok", "service": "campuscycle-api"}


@router.get("/filters")
def filters():
    return get_filter_options(load_rides())


@router.get("/kpis")
def kpis(
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
):
    return compute_kpis(_filtered(season, weather, workingday, year, date_from, date_to, hour, holiday))


@router.get("/records")
def records(
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
    q: Optional[str] = None,
    sort_by: str = Query("datetime"),
    sort_dir: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    df = _filtered(season, weather, workingday, year, date_from, date_to, hour, holiday, q)
    allowed = {
        "datetime",
        "hr",
        "season_name",
        "weather_name",
        "temp_c",
        "humidity_pct",
        "windspeed_scaled",
        "casual",
        "registered",
        "cnt",
        "workingday",
        "holiday",
    }
    if sort_by not in allowed:
        sort_by = "datetime"
    df = df.sort_values(sort_by, ascending=sort_dir.lower() == "asc")
    total = int(len(df))
    start = (page - 1) * page_size
    chunk = df.iloc[start : start + page_size]
    cols = [
        "datetime",
        "hr",
        "season_name",
        "weather_name",
        "weekday_name",
        "workingday",
        "holiday",
        "temp_c",
        "humidity_pct",
        "windspeed_scaled",
        "casual",
        "registered",
        "cnt",
    ]
    items = chunk[cols].copy()
    items["datetime"] = items["datetime"].astype(str)
    return {"total": total, "page": page, "page_size": page_size, "items": items.to_dict(orient="records")}


@router.get("/export")
def export_csv(
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
    q: Optional[str] = None,
):
    df = _filtered(season, weather, workingday, year, date_from, date_to, hour, holiday, q)
    cols = [
        "datetime",
        "season_name",
        "weather_name",
        "weekday_name",
        "workingday",
        "holiday",
        "temp_c",
        "humidity_pct",
        "windspeed_scaled",
        "casual",
        "registered",
        "cnt",
    ]
    buf = io.StringIO()
    out = df[cols].copy()
    out["datetime"] = out["datetime"].astype(str)
    out.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=campuscycle_export.csv"},
    )


@router.get("/charts/{chart_name}")
def charts(
    chart_name: str,
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
):
    df = _filtered(season, weather, workingday, year, date_from, date_to, hour, holiday)

    if df.empty:
        return {"labels": [], "values": [], "empty": True}

    if chart_name == "hourly":
        s = df.groupby("hr")["cnt"].mean().reindex(range(24)).fillna(0)
        return {"labels": [int(i) for i in s.index], "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "monthly":
        s = df.groupby("mnth")["cnt"].mean()
        return {"labels": [int(i) for i in s.index], "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "weekday":
        order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        s = df.groupby("weekday_name")["cnt"].mean().reindex(order).fillna(0)
        return {"labels": order, "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "season":
        order = ["Winter", "Spring", "Summer", "Fall"]
        s = df.groupby("season_name")["cnt"].mean().reindex(order).fillna(0)
        return {"labels": order, "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "weather":
        s = df.groupby("weather_name")["cnt"].mean().sort_values(ascending=False)
        return {"labels": s.index.tolist(), "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "workingday":
        s = df.groupby("workingday")["cnt"].mean()
        labels = ["Weekend/Holiday" if int(i) == 0 else "Working day" for i in s.index]
        return {"labels": labels, "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "holiday":
        s = df.groupby("holiday")["cnt"].mean()
        labels = ["Non-holiday" if int(i) == 0 else "Holiday" for i in s.index]
        return {"labels": labels, "values": [round(float(v), 2) for v in s.values]}

    if chart_name == "heatmap":
        pivot = (
            df.pivot_table(index="weekday", columns="hr", values="cnt", aggfunc="mean")
            .reindex(index=range(7), columns=range(24))
            .fillna(0)
        )
        days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        return {
            "days": days,
            "hours": list(range(24)),
            "matrix": [[round(float(v), 1) for v in row] for row in pivot.values],
        }

    if chart_name in {"temp_demand", "temp"}:
        sample = df[["temp_c", "cnt"]].dropna()
        if len(sample) > 800:
            sample = sample.sample(800, random_state=42)
        return {
            "points": [
                {"temp_c": round(float(r.temp_c), 2), "cnt": int(r.cnt)}
                for r in sample.itertuples(index=False)
            ]
        }

    if chart_name == "daily":
        s = df.groupby("dteday")["cnt"].sum().sort_index()
        return {
            "dates": [str(d.date()) for d in s.index],
            "values": [int(v) for v in s.values],
        }

    raise HTTPException(status_code=404, detail=f"Unknown chart: {chart_name}")


@router.get("/insights")
def insights(
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
):
    df = _filtered(season, weather, workingday, year, date_from, date_to, hour, holiday)
    if df.empty:
        return {"insights": []}
    peak_hour = int(df.groupby("hr")["cnt"].mean().idxmax())
    best_season = df.groupby("season_name")["cnt"].mean().idxmax()
    weather_rank = df.groupby("weather_name")["cnt"].mean().sort_values(ascending=False)
    work = df.groupby("workingday")["cnt"].mean()
    hol = df.groupby("holiday")["cnt"].mean()
    temp_corr = float(df["temp_c"].corr(df["cnt"]))
    hum_corr = float(df["humidity_pct"].corr(df["cnt"]))
    notes = [
        f"Peak average demand hour in this view: {peak_hour}:00.",
        f"Highest average season: {best_season}.",
        f"Best average weather condition: {weather_rank.index[0]}.",
        f"Working-day avg {work.get(1, 0):.1f} vs non-working {work.get(0, 0):.1f} rentals/hour.",
        f"Holiday avg {hol.get(1, 0):.1f} vs non-holiday {hol.get(0, 0):.1f} rentals/hour.",
        f"Temperature correlation with rentals: {temp_corr:.2f}; humidity correlation: {hum_corr:.2f}.",
        "Commute peaks and clear weather typically raise demand; rain and late-night hours lower it.",
    ]
    return {"insights": notes}
