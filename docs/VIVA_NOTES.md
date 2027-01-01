# CampusCycle Viva Notes

Explain the project as: cleaned hourly bike-share data, explored demand patterns, trained an interpretable Linear Regression model, and served the results through FastAPI and React with a cited RAG assistant.

## 30 likely questions

1. **What is the problem?** Estimate and explain hourly bike-share demand from calendar and weather fields.
2. **Which dataset did you use?** UCI Bike Sharing `hour.csv`, Capital Bikeshare 2011-2012, 17,379 rows.
3. **Why not only Kaggle `train.csv`?** Kaggle train covers only part of each month. UCI hour.csv is the complete hourly source.
4. **What is the target?** `cnt`, total hourly rentals.
5. **Why exclude casual and registered?** They sum to `cnt`, so they leak the answer.
6. **What does season 1 mean?** Winter. January rows use season 1.
7. **What did you do with windspeed 0?** Kept 2,180 rows as calm / no measured wind.
8. **What about humidity 0?** Kept 22 unusual rows and flagged them with `hum_zero`.
9. **Were there missing values?** None in the current raw file. Median fill remains as a safety net.
10. **What is `workingday`?** 1 when the day is neither weekend nor holiday.
11. **Name three EDA findings.** Commute peaks near 08:00 and 17:00; rain lowers demand; registered riders dominate peaks.
12. **Why chronological split?** Random shuffle would let future hours leak into training.
13. **What is the baseline?** Training mean demand for the same hour and working-day flag.
14. **Why Linear Regression?** It is the required interpretable model for this coursework.
15. **What are the LR metrics?** MAE 98.69, RMSE 133.82, R² 0.632 on the holdout set.
16. **Did LR beat the baseline?** Yes. Baseline MAE is 101.55.
17. **Why report Random Forest?** Comparison only. RF MAE is 66.48, but the served model remains Linear Regression.
18. **Where does LR underfit?** Morning and evening commute hours, where demand jumps quickly.
19. **Can predictions be negative?** No. The API clips predictions at 0.
20. **What does the Predictions page do?** Collects one scenario and returns a model estimate plus metrics and limitations.
21. **What does Scenario do?** Compares two scenarios side by side and labels them as estimates.
22. **Do dashboard numbers come from React?** No. KPIs, charts, and tables come from FastAPI.
23. **Which filters are shared?** Date range, season, weather, working day, holiday, plus year and hour.
24. **How does search work?** Records search matches season, weather, weekday, or datetime text.
25. **What is RAG?** Retrieve relevant document chunks, then answer with citations.
26. **Why route numeric questions to analytics?** The LLM must not invent dataset totals.
27. **What happens without XAI_API_KEY?** The assistant returns a grounded English retrieval answer with source titles.
28. **Name two public RAG sources.** UCI Bike Sharing Dataset and NACTO Bike Share Station Siting Guide.
29. **What is a current limitation?** The model is historical and citywide, not a live station forecast.
30. **How would you deploy?** Backend as a Vercel FastAPI function, frontend as a Vercel Vite site with `VITE_API_URL` pointing at the live API.

## 5 small changes an examiner might ask

1. **Add a year filter default of 2012.** In `frontend/src/hooks/useFilters.js`, change the empty year value from `all` to `2012`. Restart the frontend and confirm KPIs drop to 2012 only.
2. **Show RMSE on the Overview page.** Call `api.modelMetrics()` in `Overview.jsx` and render `metrics.rmse` from the API. Do not hardcode 133.82.
3. **Change the page size from 20 to 10.** In `Explore.jsx`, change `page_size: 20` to `10` in the records request and the pager math.
4. **Add a humidity chart to Insights.** Create a `/api/charts/humidity` branch that groups mean `cnt` by humidity bins, then add a Recharts panel that reads that endpoint.
5. **Force weekend-only KPIs.** Set the working-day filter to `0` and show that total rentals and peak hour change. Explain that the API, not the UI, recomputed the values.
