function renderInline(text) {
  const parts = String(text).split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
  return parts.map((part, index) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return <strong key={index}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return <code key={index}>{part.slice(1, -1)}</code>;
    }
    return <span key={index}>{part}</span>;
  });
}

export default function MarkdownText({ text }) {
  const lines = String(text || '').split('\n');
  const blocks = [];
  let list = [];
  let listType = 'ul';
  let code = [];
  let inCode = false;

  const flushList = () => {
    if (!list.length) return;
    const Tag = listType;
    blocks.push(
      <Tag key={`list-${blocks.length}`} className="answer-list">
        {list.map((item, index) => (
          <li key={index}>{renderInline(item)}</li>
        ))}
      </Tag>,
    );
    list = [];
    listType = 'ul';
  };

  const flushCode = () => {
    if (!code.length) return;
    blocks.push(
      <pre key={`code-${blocks.length}`} className="answer-code">
        <code>{code.join('\n')}</code>
      </pre>,
    );
    code = [];
  };

  lines.forEach((line) => {
    if (line.trim().startsWith('```')) {
      if (inCode) {
        flushCode();
        inCode = false;
      } else {
        flushList();
        inCode = true;
      }
      return;
    }
    if (inCode) {
      code.push(line);
      return;
    }
    const trimmed = line.trim();
    if (!trimmed) {
      flushList();
      return;
    }
    if (/^[-*]\s+/.test(trimmed)) {
      if (listType !== 'ul') flushList();
      listType = 'ul';
      list.push(trimmed.replace(/^[-*]\s+/, ''));
      return;
    }
    if (/^\d+\.\s+/.test(trimmed)) {
      if (listType !== 'ol') flushList();
      listType = 'ol';
      list.push(trimmed.replace(/^\d+\.\s+/, ''));
      return;
    }
    flushList();
    blocks.push(
      <p key={`p-${blocks.length}`} className="answer-p">
        {renderInline(trimmed)}
      </p>,
    );
  });
  flushList();
  flushCode();

  return <div className="answer-body">{blocks}</div>;
}
