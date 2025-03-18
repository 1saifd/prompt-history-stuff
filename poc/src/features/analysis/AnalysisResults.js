import React from 'react';

const AnalysisResults = ({ analysis, response, error, loading }) => {
  if (loading) return <p>Loading analysis...</p>;
  if (error) return <div className="error"><p>{error}</p></div>;

  return (
    <>
      {response && (
        <div className="response">
          <h3>AI Response:</h3>
          <p>{response}</p>
        </div>
      )}
      
      {analysis && (
        <div className="analysis">
          {Object.entries(analysis).map(([key, value]) => (
            <div key={key} className="analysis-section">
              <h3>{key.charAt(0).toUpperCase() + key.slice(1).replace(/_/g, ' ')}:</h3>
              <p>{value}</p>
            </div>
          ))}
        </div>
      )}
    </>
  );
};

export default AnalysisResults;
