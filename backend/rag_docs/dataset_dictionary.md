# CampusCycle dataset dictionary (project note)

Source name: CampusCycle project data dictionary  
URL: local file docs/data_dictionary.md  
Licence: coursework documentation derived from the UCI CC BY 4.0 dataset.

Hourly fields include season, year, month, hour, holiday, weekday, workingday, weather, temperature, humidity, windspeed, casual, registered, and cnt. Season 1 is Winter because January records use season 1. `cnt` is the modeling target. Casual and registered are EDA fields only.

See docs/cleaning_decisions.md for windspeed=0 and humidity=0 handling.
