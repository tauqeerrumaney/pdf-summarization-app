import React from 'react';

function SummaryDisplay({ summary, onDownload }) {
  if (!summary) return null;
  
  return (
    <div>
      <h2>Summary</h2>
      <pre>{summary}</pre>
      <button onClick={onDownload}>Download Summary</button>
    </div>
  );
}

export default SummaryDisplay;

