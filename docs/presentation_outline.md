# CampusCycle presentation outline

1. Title: CampusCycle — Smart Bicycle Demand Intelligence. Creator: Abaid ur Rehman
2. Problem: operators need to see when demand rises and why
3. Dataset: UCI hourly Capital Bikeshare 2011-2012; Kaggle family link
4. Cleaning: season 1 = Winter, windspeed 0 kept, humidity 0 flagged, leakage rule
5. EDA: hour peaks, weekend shape, weather, heatmap
6. Model: chronological split, hour+workingday baseline, Linear Regression required
7. Results: baseline vs LR vs RF; LR underfits commute peaks
8. App demo: Overview, Explore, Insights/analytics, Predictions, Scenario compare, AI Assistant, and About are live and working
9. RAG: classify, analytics for numbers, cited public sources, and Grok Build API answers from xAI
10. Hosting and close: Vercel frontend and API, GitHub public repo, professional site polish, LinkedIn post published. Render is not used. Live demo: https://campuscycle-ui.vercel.app with API https://campuscycle-api.vercel.app
