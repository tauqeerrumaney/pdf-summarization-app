import React, { useState } from 'react';
import axios from 'axios';

function App() {
  const [file, setFile] = useState(null);
  const [model, setModel] = useState('bart');
  const [summary, setSummary] = useState('');

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleModelChange = (e) => {
    setModel(e.target.value);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      alert("Please upload a PDF file");
      return;
    }
    const formData = new FormData();
    formData.append('file', file);
    formData.append('model', model);

    try {
      const response = await axios.post('http://localhost:8000/summarize/', formData);
      console.log("✅ Backend response:", response.data);
      console.log("✅ Summary from backend:", response.data.summary);
      setSummary(response.data.summary);
    } catch (err) {
      console.error("❌ API error", err.response ? err.response.data : err);
    }
  };

  return (
    <div style={{ margin: '2rem' }}>
      <h1>PDF Summarization App</h1>
      <form onSubmit={handleSubmit}>
        <input type="file" accept="application/pdf" onChange={handleFileChange} />
        <select value={model} onChange={handleModelChange}>
          <option value="bart">BART</option>
          <option value="gpt3">GPT-3</option>
        </select>
        <button type="submit">Summarize</button>
      </form>

      {summary && (
        <div style={{ marginTop: '2rem' }}>
          <h2>Summary</h2>
          <pre style={{ whiteSpace: 'pre-wrap' }}>{summary}</pre>
        </div>
      )}
    </div>
  );
}

export default App;
