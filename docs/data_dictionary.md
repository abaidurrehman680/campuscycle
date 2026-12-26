# CampusCycle Data Dictionary

**Primary file used:** UCI Bike Sharing `hour.csv` (17,379 hourly records, 2011-01-01 to 2012-12-31).  
**Same source family as Kaggle:** [Bike Sharing Demand](https://www.kaggle.com/c/bike-sharing-demand).  
**UCI:** [Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset).  
**Licence / terms:** UCI dataset is publicly available for research citation (Fanaee-T & Gama, 2013). Check Kaggle competition rules before redistributing `train.csv` in a public repository.

If a Kaggle `train.csv` is placed in `backend/data/raw/`, the cleaner maps `datetime`, `weather`, `humidity`, and `count` onto the hourly schema.

## Columns

| Column | Meaning |
|--------|---------|
| instant | Record index |
| dteday / datetime | Date and hour timestamp |
| season | 1 Winter, 2 Spring, 3 Summer, 4 Fall |
| yr | 0 = 2011, 1 = 2012 |
| mnth | Month 1-12 |
| hr | Hour 0-23 |
| holiday | 1 if holiday |
| weekday | 0 Sunday ... 6 Saturday |
| workingday | 1 if neither weekend nor holiday |
| weathersit | 1 Clear, 2 Mist, 3 Light rain/snow, 4 Heavy rain/snow |
| temp | Normalized Celsius (`temp * 41` ≈ °C) |
| atemp | Normalized feeling temperature (`atemp * 50` ≈ °C) |
| hum | Normalized humidity (`hum * 100` = %) |
| windspeed | Normalized wind (`windspeed * 67`) |
| casual | Non-registered rentals (EDA only) |
| registered | Registered rentals (EDA only) |
| cnt | Total rentals = casual + registered (**model target**) |
| is_weekend | 1 if weekday is Saturday or Sunday |

## Modeling rule

`casual` and `registered` are never model inputs. They sum to the target and would leak the answer.
