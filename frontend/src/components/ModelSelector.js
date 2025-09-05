import React from 'react';

function ModelSelector({ model, onChange }) {
  return (
    <select value={model} onChange={(e) => onChange(e.target.value)}>
      <option value="bart">BART</option>
      <option value="gpt3">GPT-3</option>
    </select>
  );
}

export default ModelSelector;

