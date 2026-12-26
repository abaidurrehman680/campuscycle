# What drives bicycle-sharing demand

Bike-share rentals are strongly tied to time, calendar, and weather. These notes summarize commonly observed patterns in urban bike-sharing research and in the CampusCycle historical dataset.

## Time and calendar

- **Hour of day**: Commute cities usually show morning and evening peaks on working days. Late night and early morning hours are typically quiet.
- **Working day vs weekend**: Registered users often dominate weekday commute peaks. Casual users are relatively stronger on weekends and holidays.
- **Season**: Warmer months generally support higher average demand than winter, all else equal.
- **Year**: Systems can grow over time as membership and station coverage expand. 2012 demand in this dataset is typically higher than 2011.

## Weather

- **Temperature**: Mild-to-warm temperatures are associated with more riding. Very cold conditions suppress demand.
- **Humidity and precipitation**: Rain, snow, and uncomfortable humidity reduce trip counts.
- **Wind**: Stronger wind can discourage cycling, especially for casual riders.
- **Clear weather**: Clear or partly cloudy hours usually outperform rain/snow hours.

## Operational reading

- Use demand patterns to plan rebalancing: bikes should be available near residential areas in the morning and near job centers later, depending on the city.
- Do not treat a Linear Regression estimate as a guaranteed staffing number. It is a historical model with error.
- Exact KPI values belong in the analytics dashboard. This assistant explains concepts, not live totals.
