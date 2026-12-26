# CampusCycle modeling notes

CampusCycle predicts hourly rental count (`cnt`) with Linear Regression, as required for an interpretable baseline.

## Features used

Season, month, hour, weekday, weather situation, year, holiday, working day, temperature, feeling temperature, humidity, and wind speed.

## Features deliberately excluded

- **casual** and **registered** are excluded because they add up to the target. Using them would leak the answer.
- Record index and raw timestamps are not model inputs after calendar features are extracted.

## Evaluation

- The train/test split is **chronological**: earlier hours train the model, later hours test it.
- Metrics: MAE, RMSE, and R², compared with a training-set mean by hour and working day.
- Linear Regression can underfit sharp commute peaks because demand is not perfectly linear.

## How to talk about a prediction

A scenario estimate answers: "If this hour looked like these weather and calendar conditions, what rental count would the historical linear model expect?" It is not a promise of tomorrow's station-level inventory.
