import json
import os
from pathlib import Path

import altair as alt
from dotenv import load_dotenv
from groq import Groq
import pandas as pd
import streamlit as st

load_dotenv()

REQUIRED_COLUMNS = [
    "date",
    "location",
    "temp_max_c",
    "temp_min_c",
    "rain_mm",
    "humidity_pct",
    "wind_kmph",
]

MODEL_NAME = "openai/gpt-oss-120b"
DEFAULT_CSV_PATH = Path("data/weather_daily.csv")
PROMPTS_DIR = Path("prompts")


def get_groq_api_key() -> str | None:
    try:
        if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"]:
            return str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        pass
    env_key = os.getenv("GROQ_API_KEY")
    return env_key.strip() if env_key else None


def load_prompt(filename: str) -> str:
    prompt_path = PROMPTS_DIR / filename
    return prompt_path.read_text(encoding="utf-8")


def validate_and_prepare_df(df: pd.DataFrame) -> tuple[bool, str, pd.DataFrame]:
    if df is None or df.empty:
        return False, "The uploaded CSV file is empty. Please upload a valid weather CSV.", pd.DataFrame()

    df = df.copy()
    df.columns = [str(col).strip() for col in df.columns]

    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        return (
            False,
            f"Missing required columns: {', '.join(missing_cols)}. Required columns: {', '.join(REQUIRED_COLUMNS)}.",
            pd.DataFrame(),
        )

    df["date_parsed"] = pd.to_datetime(df["date"], errors="coerce")
    df["location"] = df["location"].astype(str).str.strip()

    numeric_cols = ["temp_max_c", "temp_min_c", "rain_mm", "humidity_pct", "wind_kmph"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["date_parsed"]).copy()
    df = df[df["location"] != ""].copy()

    if df.empty:
        return False, "No valid date and location rows found after parsing.", pd.DataFrame()

    df["date_str"] = df["date_parsed"].dt.strftime("%Y-%m-%d")
    df["heavy_rain_flag"] = df["rain_mm"].fillna(-1) > 64.5
    df["heat_flag"] = df["temp_max_c"].fillna(-999) > 40.0
    df["has_missing_reading"] = df[numeric_cols].isna().any(axis=1)

    def build_flag_label(row: pd.Series) -> str:
        flags = []
        if row["heavy_rain_flag"]:
            flags.append("Heavy Rain (>64.5 mm)")
        if row["heat_flag"]:
            flags.append("Extreme Heat (>40°C)")
        if row["has_missing_reading"]:
            flags.append("Missing Reading")
        return ", ".join(flags) if flags else "Normal"

    df["flags_summary"] = df.apply(build_flag_label, axis=1)
    df = df.sort_values("date_parsed").reset_index(drop=True)
    return True, "", df


def compute_pandas_summary(filtered_df: pd.DataFrame) -> dict:
    numeric_cols = ["temp_max_c", "temp_min_c", "rain_mm", "humidity_pct", "wind_kmph"]
    missing_per_col = {col: int(filtered_df[col].isna().sum()) for col in numeric_cols}

    return {
        "days_count": int(len(filtered_df)),
        "date_start": filtered_df["date_str"].iloc[0],
        "date_end": filtered_df["date_str"].iloc[-1],
        "heavy_rain_days": int(filtered_df["heavy_rain_flag"].sum()),
        "heat_days": int(filtered_df["heat_flag"].sum()),
        "missing_reading_days": int(filtered_df["has_missing_reading"].sum()),
        "total_rain_mm": round(float(filtered_df["rain_mm"].fillna(0).sum()), 1),
        "max_temp_c": None if filtered_df["temp_max_c"].isna().all() else round(float(filtered_df["temp_max_c"].max()), 1),
        "min_temp_c": None if filtered_df["temp_min_c"].isna().all() else round(float(filtered_df["temp_min_c"].min()), 1),
        "avg_temp_max_c": None if filtered_df["temp_max_c"].isna().all() else round(float(filtered_df["temp_max_c"].mean()), 1),
        "avg_humidity_pct": None if filtered_df["humidity_pct"].isna().all() else round(float(filtered_df["humidity_pct"].mean()), 1),
        "max_wind_kmph": None if filtered_df["wind_kmph"].isna().all() else round(float(filtered_df["wind_kmph"].max()), 1),
        "missing_per_col": missing_per_col,
    }


def call_groq(client: Groq, system_prompt: str, user_payload: str, json_mode: bool = False) -> str:
    kwargs = {
        "model": MODEL_NAME,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_payload},
        ],
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**kwargs)
    content = response.choices[0].message.content if response.choices else ""
    if not content or not content.strip():
        raise ValueError("Groq returned an empty response.")
    return content.strip()


def parse_and_ground_advisories(raw_json_text: str, valid_dates: set[str]) -> tuple[list[dict], list[str]]:
    cleaned = raw_json_text.strip()
    if cleaned.startswith("`"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("`"):
            lines = lines[1:]
        if lines and lines[-1].startswith("`"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    parsed = json.loads(cleaned)
    items = parsed.get("advisories") if isinstance(parsed, dict) else None
    if not isinstance(items, list) or len(items) == 0:
        raise ValueError("Advisory JSON missing a non-empty 'advisories' list.")

    grounded = []
    rejected_dates = []
    for entry in items:
        if not isinstance(entry, dict):
            continue
        d_str = str(entry.get("date", "")).strip()
        if d_str not in valid_dates:
            rejected_dates.append(d_str or "<missing>")
            continue
        grounded.append(
            {
                "date": d_str,
                "irrigation": str(entry.get("irrigation", "")).strip() or "No guidance provided.",
                "spraying": str(entry.get("spraying", "")).strip() or "No guidance provided.",
                "outdoor_work": str(entry.get("outdoor_work", "")).strip() or "No guidance provided.",
            }
        )

    if not grounded:
        raise ValueError("None of the returned advisory dates matched the selected date range.")

    return grounded, rejected_dates


def build_charts(filtered_df: pd.DataFrame) -> None:
    chart_df = filtered_df.copy()
    chart_df["temp_max_plot"] = chart_df["temp_max_c"].fillna(0)
    chart_df["rain_plot"] = chart_df["rain_mm"].fillna(0)

    temp_chart = (
        alt.Chart(chart_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("date_str:N", title="Date"),
            y=alt.Y("temp_max_c:Q", title="Max Temperature (°C)"),
            tooltip=["date_str", "temp_max_c", "temp_min_c", "heat_flag"],
        )
        .properties(title="Daily Max Temperature (°C)", height=260)
    )

    heat_points = (
        alt.Chart(chart_df[chart_df["heat_flag"]])
        .mark_point(color="red", size=90, shape="triangle")
        .encode(
            x="date_str:N",
            y="temp_max_c:Q",
            tooltip=["date_str", "temp_max_c", "flags_summary"],
        )
    )

    rain_bars = (
        alt.Chart(chart_df)
        .mark_bar()
        .encode(
            x=alt.X("date_str:N", title="Date"),
            y=alt.Y("rain_plot:Q", title="Rainfall (mm)"),
            color=alt.condition(
                alt.datum.heavy_rain_flag,
                alt.value("#d95f02"),
                alt.value("#2b8cbe"),
            ),
            tooltip=["date_str", "rain_mm", "heavy_rain_flag", "flags_summary"],
        )
        .properties(title="Daily Rainfall (mm) — Orange = Heavy Rain (>64.5 mm)", height=260)
    )

    col1, col2 = st.columns(2)
    with col1:
        st.altair_chart(temp_chart + heat_points, use_container_width=True)
    with col2:
        st.altair_chart(rain_bars, use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="Weather Report & Farm Advisory", layout="wide")
    st.title("Weather Report & Farm Advisory")
    st.warning(
        "Historical Data Notice: This tool summarizes uploaded/historical weather readings only. "
        "It is NOT an official weather forecast and does not predict future weather."
    )

    api_key = get_groq_api_key()
    if not api_key:
        st.error(
            "GROQ_API_KEY was not found. Set it in your environment/.env locally or in Streamlit Secrets on deployment."
        )
        st.stop()

    uploaded_file = st.file_uploader("Upload weather_daily.csv", type=["csv"])

    raw_df = None
    source_label = ""
    try:
        if uploaded_file is not None:
            raw_df = pd.read_csv(uploaded_file)
            source_label = f"Uploaded file: {uploaded_file.name}"
        elif DEFAULT_CSV_PATH.exists():
            raw_df = pd.read_csv(DEFAULT_CSV_PATH)
            source_label = f"Default sample dataset: {DEFAULT_CSV_PATH}"
        else:
            st.info("Please upload a CSV file with columns: " + ", ".join(REQUIRED_COLUMNS))
            st.stop()
    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV file is empty.")
        st.stop()
    except Exception as exc:
        st.error(f"Could not read the CSV file: {exc}")
        st.stop()

    is_valid, err_msg, df = validate_and_prepare_df(raw_df)
    if not is_valid:
        st.error(err_msg)
        st.stop()

    st.caption(f"{source_label} | Valid rows: {len(df)}")
    with st.expander("Preview Validated Weather Data", expanded=False):
        st.dataframe(
            df[["date_str", "location", "temp_max_c", "temp_min_c", "rain_mm", "humidity_pct", "wind_kmph", "flags_summary"]],
            use_container_width=True,
        )

    locations = sorted(df["location"].unique().tolist())
    col_loc, col_start, col_end = st.columns([2, 1, 1])

    with col_loc:
        selected_location = st.selectbox("Select Location", locations)

    loc_df = df[df["location"] == selected_location].copy()
    min_date = loc_df["date_parsed"].min().date()
    max_date = loc_df["date_parsed"].max().date()

    with col_start:
        start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
    with col_end:
        end_date = st.date_input("End Date", value=min(max_date, min_date + pd.Timedelta(days=6)), min_value=min_date, max_value=max_date)

    if start_date > end_date:
        st.error("Start Date cannot be after End Date.")
        st.stop()

    mask = (loc_df["date_parsed"].dt.date >= start_date) & (loc_df["date_parsed"].dt.date <= end_date)
    filtered_df = loc_df.loc[mask].copy().sort_values("date_parsed").reset_index(drop=True)

    if filtered_df.empty:
        st.warning(f"No weather rows found for {selected_location} between {start_date} and {end_date}.")
        st.stop()

    summary_stats = compute_pandas_summary(filtered_df)

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Days in Range", summary_stats["days_count"])
    m2.metric("Total Rain (mm)", summary_stats["total_rain_mm"])
    m3.metric("Heavy Rain Days (>64.5 mm)", summary_stats["heavy_rain_days"])
    m4.metric("Heat Days (>40°C)", summary_stats["heat_days"])
    m5.metric("Missing Reading Days", summary_stats["missing_reading_days"])

    if summary_stats["missing_reading_days"] > 0:
        st.info(
            f"Note: {summary_stats['missing_reading_days']} day(s) in this range contain missing readings: "
            + ", ".join(f"{k}={v}" for k, v in summary_stats["missing_per_col"].items() if v > 0)
        )

    build_charts(filtered_df)

    target_language = st.selectbox(
        "Translate Summary & Advisory Into Regional Language",
        ["English (No Translation)", "Tamil", "Hindi", "Telugu", "Kannada", "Malayalam"],
    )

    if st.button("Generate Summary & Farm Advisory", type="primary"):
        slice_cols = [
            "date_str",
            "location",
            "temp_max_c",
            "temp_min_c",
            "rain_mm",
            "humidity_pct",
            "wind_kmph",
            "heavy_rain_flag",
            "heat_flag",
            "has_missing_reading",
        ]
        minimal_records = filtered_df[slice_cols].to_dict(orient="records")
        payload_dict = {
            "selected_location": selected_location,
            "selected_date_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
            },
            "pandas_summary": summary_stats,
            "daily_readings": minimal_records,
        }
        payload_json = json.dumps(payload_dict, indent=2)

        client = Groq(api_key=api_key)

        try:
            weekly_prompt = load_prompt("weekly_summary.txt")
            summary_text = call_groq(client, weekly_prompt, payload_json, json_mode=False)
        except Exception as exc:
            st.error(f"Failed to generate weekly summary via Groq: {exc}")
            st.stop()

        try:
            advisory_prompt = load_prompt("daily_advisory.txt")
            raw_advisory_json = call_groq(client, advisory_prompt, payload_json, json_mode=True)
            valid_dates_set = set(filtered_df["date_str"].tolist())
            advisories, rejected_dates = parse_and_ground_advisories(raw_advisory_json, valid_dates_set)
        except Exception as exc:
            st.error(f"Failed to generate or validate day-wise advisories: {exc}")
            st.stop()

        advisory_df = pd.DataFrame(advisories)
        display_df = pd.merge(
            filtered_df[["date_str", "temp_max_c", "temp_min_c", "rain_mm", "humidity_pct", "wind_kmph", "flags_summary"]],
            advisory_df,
            left_on="date_str",
            right_on="date",
            how="left",
        ).drop(columns=["date"])

        st.session_state["summary_text"] = summary_text
        st.session_state["display_df"] = display_df
        st.session_state["rejected_dates"] = rejected_dates
        st.session_state["translated_text"] = None
        st.session_state["translated_lang"] = None

    if "summary_text" in st.session_state and "display_df" in st.session_state:
        st.subheader("Weekly / Period Weather Summary")
        st.write(st.session_state["summary_text"])

        if st.session_state.get("rejected_dates"):
            st.warning(
                "Ignored out-of-range or ungrounded advisory dates returned by model: "
                + ", ".join(st.session_state["rejected_dates"])
            )

        st.subheader("Day-Wise Farm Advisory Table")
        st.dataframe(st.session_state["display_df"], use_container_width=True)

        if target_language != "English (No Translation)":
            if st.session_state.get("translated_lang") != target_language or not st.session_state.get("translated_text"):
                try:
                    translate_prompt = load_prompt("translate_advisory.txt")
                    to_translate = json.dumps(
                        {
                            "target_language": target_language,
                            "summary": st.session_state["summary_text"],
                            "advisories": st.session_state["display_df"].to_dict(orient="records"),
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                    client = Groq(api_key=api_key)
                    translated = call_groq(client, translate_prompt, to_translate, json_mode=False)
                    st.session_state["translated_text"] = translated
                    st.session_state["translated_lang"] = target_language
                except Exception as exc:
                    st.error(f"Translation failed: {exc}")

            if st.session_state.get("translated_text"):
                st.subheader(f"Translated Output ({target_language})")
                st.markdown(st.session_state["translated_text"])


if __name__ == "__main__":
    main()

