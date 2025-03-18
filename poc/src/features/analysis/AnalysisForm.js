import React from 'react';

const AnalysisForm = ({ input, loading, onInputChange, onSubmit }) => {
  return (
    <div className="analysis-container">
      <div className="form-container">
        <div className="form-instructions">
          <p>
            <span role="img" aria-label="sparkles">✨</span>
            {" "}Describe your concept or idea in detail for the best results
          </p>
        </div>
        <form onSubmit={onSubmit} className="input-form">
          <textarea
            value={input}
            onChange={(e) => onInputChange(e.target.value)}
            placeholder="Example: A blockchain-based supply chain tracking system for pharmaceutical products..."
            disabled={loading}
            rows={6}
          />
          <button type="submit" disabled={loading || !input.trim()}>
            {loading ? (
              <span className="button-content">
                <span className="spinner"></span>
                Analyzing your concept...
              </span>
            ) : (
              'Generate Analysis'
            )}
          </button>
        </form>
        <div className="form-helper">
          <p>Your analysis will include risks, use cases, recommendations, and stakeholder insights</p>
        </div>
      </div>
    </div>
  );
};

export default AnalysisForm;
