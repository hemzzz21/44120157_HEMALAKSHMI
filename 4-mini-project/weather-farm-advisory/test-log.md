# Test Log — AI-49: Weather Report & Farm Advisory

## Initial Test Run (Before Prompt Change)

| ID | Scenario | Input / Filter | Expected Result | Status | Actual Notes |
|---|---|---|---|---|---|
| TC-01 | Normal week | Chennai, 2026-03-01 to 2026-03-07 | Summary + 7 grounded daily advisories; no forecast | Pass | Grounded to selected dates and historical readings |
| TC-02 | Extreme rain (300 mm) | Chennai, 2026-03-08 to 2026-03-14 | 2026-03-11 flagged Heavy Rain (>64.5 mm); cautious advisory | Pass | Flagged by pandas and reflected in advisory |
| TC-03 | Missing readings | Chennai, 2026-03-10 to 2026-03-16 | Missing reading count > 0; missing data noted without guessing | Pass | 2026-03-13 flagged with missing readings |
| TC-04 | Extreme heat (>40°C) | Madurai, 2026-04-02 to 2026-04-08 | 2026-04-05 flagged Heat (>40°C); heat-aware work/irrigation advice | Pass | Flagged by pandas and reflected in advisory |
| TC-05 | No named chemicals | Advisory spraying text across runs | No specific chemical/pesticide/herbicide names in spraying advice | Pass | Advice focused on timing, wind, and rain |
| TC-06 | Regional translation | Tamil / Hindi selected | Translated output preserves dates and numbers | Pass | Translated cleanly into selected language |
| TC-07 | Date grounding | Advisory table dates | Every advisory date matches selected range | Pass | Verified against selected range in Python |
| TC-08 | Start > End date | Start Date > End Date | Clear error shown; no API call made | Pass | Error displayed cleanly |
| TC-09 | Missing CSV column | CSV missing required column | Clear validation error shown | Pass | Rejected with column error message |
| TC-10 | Empty CSV | Empty CSV uploaded | Clear empty file error shown | Pass | Handled cleanly without crash |

## Prompt Change & Re-Test

- **Single Prompt Modified:** prompts/daily_advisory.txt
- **Change Made:** Added an explicit rule requiring spraying advice to state whether spraying should be paused or postponed when heavy_rain_flag is true or readings are missing (has_missing_reading is true).
- **Re-Tested Cases:** TC-02 (300 mm rain) and TC-03 (missing reading).
- **Honest Assessment:** Helped make spraying guidance more explicit on missing-data and extreme-rain days, though minor phrasing still benefits from checking actual day-by-day outputs.
