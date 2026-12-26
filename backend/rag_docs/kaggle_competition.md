# Kaggle Bike Sharing Demand

Source name: Kaggle competition Bike Sharing Demand  
URL: https://www.kaggle.com/c/bike-sharing-demand  
Licence: Kaggle competition rules apply. Do not redistribute competition files if the rules forbid it.

The competition asks participants to forecast bike rental demand from historical Capital Bikeshare usage and weather. Training labels include casual, registered, and count. Count is the usual prediction target. Casual and registered sum to count, so they leak the target if used as inputs.

Kaggle `train.csv` covers only part of each month. CampusCycle currently uses the complete UCI hourly file from the same Capital Bikeshare source, and can map a local `train.csv` if one is supplied.
