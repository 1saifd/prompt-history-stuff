import React, { useState, useEffect } from 'react';
import { fetchUseCaseDiagram } from '../../services/api';
import { jsonToPlantUml, getPlantUmlUrl } from '../../utils/plantUmlHelper';
import './UseCaseDiagrams.css';

const UseCaseDiagrams = ({ analysis }) => {
  const [diagramData, setDiagramData] = useState(null);
  const [plantUmlCode, setPlantUmlCode] = useState('');
  const [diagramUrl, setDiagramUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const loadDiagramData = async () => {
      if (!analysis || !analysis.use_cases) return;
      
      setLoading(true);
      try {
        const response = await fetchUseCaseDiagram(analysis.use_cases);
        
        let parsedData;
        try {
          // First try to parse the diagram data
          parsedData = JSON.parse(response.diagram_data);
        } catch (parseError) {
          console.error("JSON parsing error:", parseError);
          // If there's a parsing error, create a default structure
          parsedData = {
            actors: ["System User"],
            use_cases: ["Primary Function"],
            relationships: [{ actor: "System User", use_cases: ["Primary Function"] }]
          };
          setError("Could not parse diagram data - showing default structure");
        }
        
        setDiagramData(parsedData);
        
        // Generate PlantUML code from the data
        const umlCode = jsonToPlantUml(parsedData);
        setPlantUmlCode(umlCode);
        
        // Generate the URL for the diagram
        if (umlCode) {
          const url = getPlantUmlUrl(umlCode);
          setDiagramUrl(url);
        }
        
        // If the backend indicated an error but still provided default data
        if (response.error) {
          setError(response.error);
        }
      } catch (err) {
        console.error("API call error:", err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadDiagramData();
  }, [analysis]);

  if (loading) return <div className="loading-indicator">Loading use case diagram...</div>;
  if (!diagramData) return <div className="no-data-message">No diagram data available. Please submit an analysis first.</div>;

  return (
    <div className="use-case-diagrams">
      <h2>Use Case Diagram</h2>
      {error && <div className="error-message">{error}</div>}
      
      <div className="diagram-container">
        {diagramUrl && (
          <img 
            src={diagramUrl} 
            alt="Use Case Diagram" 
            onError={(e) => {
              e.target.onerror = null;
              setError("Failed to load diagram image. The diagram may be too complex.");
            }}
            className="diagram-image"
          />
        )}
      </div>
      
      <div className="relationships-section">
        <h3>Relationships</h3>
        <ul className="relationships-list">
          {diagramData.relationships && diagramData.relationships.map((rel, index) => (
            <li key={index} className="relationship-item">
              <span className="actor">{rel.actor}</span>
              <span className="arrow">→</span>
              <span className="use-cases">{rel.use_cases ? rel.use_cases.join(', ') : 'N/A'}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default UseCaseDiagrams;
