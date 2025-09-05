import React from 'react';

function FileUpload({ onFileChange }) {
  return (
    <input type="file" accept="application/pdf" onChange={(e) => onFileChange(e.target.files[0])} />
  );
}

export default FileUpload;
