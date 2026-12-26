# Cleaning Decisions

These decisions are applied by `backend/scripts/download_data.py`.

## Schema and types

- Required hourly columns are checked before cleaning.
- Dates are parsed; hour, month, season, weather, and weekday codes are coerced to numbers.
- Kaggle-style names (`datetime`, `weather`, `humidity`, `count`) are renamed if present.

## Duplicates and invalid records

- Duplicate `dteday + hr` timestamps are dropped (keep first). In the current `hour.csv` extract, 0 duplicates were found.
- Hours outside 0-23, months outside 1-12, seasons outside 1-4, weather outside 1-4, and weekdays outside 0-6 are removed.
- Negative rental counts are removed.

## Season codes

January rows have `season = 1`. Therefore season 1 is documented as **Winter**, 2 Spring, 3 Summer, 4 Fall. Some public copies of the UCI readme swap spring/winter labels; CampusCycle follows the dates.

## Weather quirks

- `windspeed == 0` appears in **2,180** hourly rows. These are kept and treated as calm / no measured wind, not as missing values.
- `hum == 0` appears in **22** rows. Humidity of 0% is unusual but inside the stored 0-1 range, so rows are kept and flagged with `hum_zero = 1` rather than imputed.
- No missing values were found in the current raw file. Median fill remains in the script as a safety net.

## Target integrity

- `cnt` equals `casual + registered` on the source extract. Both parts stay available for EDA charts only.

## Derived fields

- `year`, `season_name`, `weather_name`, `weekday_name`
- `temp_c`, `atemp_c`, `humidity_pct`, `windspeed_scaled`
- `datetime`, `is_weekend`, `hum_zero`, `windspeed_zero`
