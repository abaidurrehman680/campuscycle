import { API_URL } from '../api/client';

export default function About() {
  return (
    <div className="page">
      <div className="section-head">
        <div>
          <h1>About and methodology</h1>
          <p>Dataset source, cleaning, features, Linear Regression, RAG design, and limits.</p>
        </div>
      </div>
      <div className="chart-grid">
        <div className="panel">
          <h3>Dataset</h3>
          <p>
            Hourly Capital Bikeshare records from the UCI Bike Sharing Dataset, the complete source
            behind the Kaggle Bike Sharing Demand family. Coverage: 2011–2012, Washington D.C.
          </p>
          <p>
            UCI:{' '}
            <a href="https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset" target="_blank" rel="noreferrer">
              Bike Sharing Dataset
            </a>
            <br />
            Kaggle:{' '}
            <a href="https://www.kaggle.com/c/bike-sharing-demand" target="_blank" rel="noreferrer">
              Bike Sharing Demand
            </a>
          </p>
          <p className="muted">
            Live API:{' '}
            <a href={API_URL} target="_blank" rel="noreferrer">
              {API_URL}
            </a>
          </p>
        </div>
        <div className="panel">
          <h3>Cleaning</h3>
          <ul className="insight-list">
            <li>Duplicate timestamps removed; invalid hours, seasons, and weather codes dropped.</li>
            <li>Season 1 mapped to Winter because January is season 1.</li>
            <li>windspeed = 0 kept as calm; humidity = 0 kept and flagged.</li>
            <li>Derived fields include is_weekend and converted temperature, humidity, and wind.</li>
          </ul>
        </div>
        <div className="panel">
          <h3>Machine learning</h3>
          <p>
            The required model is Linear Regression for hourly <code>cnt</code>. Casual and
            registered counts are excluded to prevent leakage. Evaluation uses a chronological
            80/20 split. The baseline is the training mean by hour and working day. Random Forest
            and log1p Linear Regression are comparison models only.
          </p>
        </div>
        <div className="panel">
          <h3>RAG assistant</h3>
          <p>
            Questions are classified first. Numeric dataset questions go to analytics functions.
            Knowledge questions retrieve cited public documents from FAISS. The live assistant
            generates cited English answers with the Grok API.
          </p>
        </div>
      </div>
      <div className="panel" style={{ marginTop: '1rem' }}>
        <h3>Limitations</h3>
        <ul className="insight-list">
          <li>The dataset is historical 2011–2012 citywide demand, not live station inventory.</li>
          <li>Linear Regression underfits sharp commute peaks.</li>
          <li>Scenario numbers are model estimates, not an operations forecast.</li>
        </ul>
      </div>
      <div className="panel" style={{ marginTop: '1rem' }}>
        <h3>Stack</h3>
        <div className="stack-list">
          {['Python', 'Pandas', 'NumPy', 'Matplotlib', 'Seaborn', 'Scikit-learn', 'LangChain', 'FAISS', 'FastAPI', 'React', 'Recharts', 'Docker', 'Vercel'].map((item) => (
            <span key={item}>{item}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
