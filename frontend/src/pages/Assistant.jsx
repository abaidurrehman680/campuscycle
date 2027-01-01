import { useEffect, useState } from 'react';
import { api } from '../api/client';
import MarkdownText from '../components/MarkdownText';
import StatusBanner from '../components/StatusBanner';
import { cleanSnippet, sourceTitle } from '../utils/ragDisplay';

const SUGGESTIONS = [
  'What factors commonly drive bike-share demand?',
  'How do working days differ from weekends?',
  'Why were casual and registered excluded from the model?',
  'How many total rentals are in 2012?',
  'What are the limitations of this dataset?',
];

export default function Assistant() {
  const [question, setQuestion] = useState('');
  const [log, setLog] = useState([]);
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api.ragStatus().then(setStatus).catch(() => {});
  }, []);

  const ask = async (q) => {
    const text = (q || question).trim();
    if (!text) return;
    setLoading(true);
    setError('');
    setLog((L) => [...L, { role: 'user', text }]);
    setQuestion('');
    try {
      const res = await api.ragAsk(text);
      setLog((L) => [...L, { role: 'bot', text: res.answer, sources: res.sources || [] }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <div className="section-head">
        <div>
          <h1>AI knowledge assistant</h1>
          <p>
            Numeric dataset questions are answered from analytics functions. Knowledge questions
            retrieve cited public sources. The model is not allowed to invent totals.
          </p>
        </div>
      </div>
      <div className="panel" style={{ marginBottom: '1rem' }}>
        <div className="muted">
          {status?.index_ready
            ? `Knowledge base ready · ${status?.doc_count ?? 0} cited sources`
            : 'Preparing the knowledge base for the first question'}
          {status?.xai_configured ? ' · Answers generated in English with citations' : ''}
        </div>
      </div>
      <StatusBanner loading={loading} error={error} />
      <div className="panel chat">
        <div className="chat-log">
          {log.length === 0 && (
            <div className="empty-state">
              <strong>Start with a question</strong>
              <p>Ask about demand drivers, commute patterns, modeling choices, or dataset totals.</p>
            </div>
          )}
          {log.map((m, i) => (
            <div key={i} className={`bubble ${m.role === 'user' ? 'user' : 'bot'}`}>
              {m.role === 'bot' ? <MarkdownText text={m.text} /> : <div>{m.text}</div>}
              {m.sources?.length > 0 && (
                <div className="sources">
                  {m.sources.map((s, j) => (
                    <div className="source" key={j}>
                      <strong>{sourceTitle(s.title)}</strong>
                      <div>{cleanSnippet(s.snippet)}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
          {SUGGESTIONS.map((s) => (
            <button key={s} type="button" className="btn btn-ghost" onClick={() => ask(s)}>
              {s}
            </button>
          ))}
        </div>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            ask();
          }}
          style={{ display: 'flex', gap: '0.6rem' }}
        >
          <input
            style={{ flex: 1 }}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about weather, commute peaks, modeling, or totals…"
          />
          <button className="btn btn-primary" disabled={loading}>
            {loading ? 'Thinking…' : 'Ask'}
          </button>
        </form>
      </div>
    </div>
  );
}
