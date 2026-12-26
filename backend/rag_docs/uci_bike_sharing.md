# UCI Bike Sharing Dataset

Source name: UCI Machine Learning Repository — Bike Sharing  
URL: https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset  
Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)  
Citation: Fanaee-T, H. (2013). Bike Sharing [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5W894

The UCI page states that the dataset contains hourly and daily counts of rental bikes between 2011 and 2012 in the Capital Bikeshare system, with weather and seasonal information. Bike-sharing systems automate rental and return. Unlike bus or subway logs, trip duration and station locations are recorded, so the system can act as a virtual sensor network for city mobility.

UCI documents season codes as 1 winter, 2 spring, 3 summer, 4 fall. CampusCycle confirmed season 1 against January dates. Weather codes are Clear, Mist, Light rain/snow, and Heavy rain/snow. Target count `cnt` is casual plus registered users.

The UCI page reports no missing values. Exact CampusCycle totals must still be computed by the analytics API, not copied from this note.
