# CampusCycle presentation outline

1. Title: CampusCycle — Smart Bicycle Demand Intelligence
2. Problem: operators need to see when demand rises and why
3. Dataset: UCI hourly Capital Bikeshare 2011-2012; Kaggle family link
4. Cleaning: season 1 = Winter, windspeed 0 kept, humidity 0 flagged, leakage rule
5. EDA: hour peaks, weekend shape, weather, heatmap
6. Model: chronological split, hour+workingday baseline, Linear Regression required
7. Results: baseline vs LR vs RF; LR underfits commute peaks
8. App demo: Overview filters, Explore search/export, Insights, Predictions, Scenario compare
9. RAG: classify, analytics for numbers, cited public sources
10. Limits and next steps: no live inventory; GitHub is public; Render required a payment method, so the live demo is on Vercel at https://campuscycle-ui.vercel.app with API https://campuscycle-api.vercel.app
