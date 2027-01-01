# LinkedIn draft

I designed and built CampusCycle end to end: the data pipeline, the statistical models, the FastAPI services, the React dashboard, and the cited knowledge assistant.

CampusCycle is a live analytics product for hourly Capital Bikeshare demand in Washington, D.C. I started with the UCI Bike Sharing hourly file for 2011-2012, 17,379 records, and treated it as a production dataset rather than a notebook exercise. I cleaned schema issues, removed duplicate timestamps, kept calm wind as a real zero, mapped seasons for operators, and built filtered KPIs that the interface reads only from the API.

On the modeling side, I trained the required Linear Regression model with a chronological 80/20 split and kept casual and registered counts out of the feature set so the target could not leak. The served model reaches MAE 98.69, RMSE 133.82, and R² 0.632 on the holdout set, ahead of an hour-and-working-day baseline. I also trained Random Forest and a log1p Linear Regression variant as comparison models, then used those diagnostics to explain why sharp commute peaks are hard for a straight-line model.

The application I shipped has every working module live:
- Overview dashboard with 3,292,679 total rentals, hourly and seasonal charts, and operational filters
- Explore page for searching, sorting, and exporting hourly records
- Insights and analytics charts for weekday, weather, holiday, monthly, and temperature patterns
- Predictions page with Linear Regression estimates and holdout actual versus predicted demand
- Scenario simulator that compares two historical conditions side by side
- RAG assistant built with LangChain and FAISS that cites public mobility sources and answers dataset totals from analytics functions
- About page covering dataset source, cleaning, model design, and limitations

I deployed the React frontend and FastAPI backend on Vercel so the work can be reviewed without a local setup.

Live dashboard: https://campuscycle-ui.vercel.app
Live API: https://campuscycle-api.vercel.app
GitHub: https://github.com/abaidurrehman680/campuscycle

This work was completed at the University of the Punjab.

#DataScience #MachineLearning #LinearRegression #FastAPI #React #Python #BikeShare #RAG #UniversityOfThePunjab #DataAnalytics
