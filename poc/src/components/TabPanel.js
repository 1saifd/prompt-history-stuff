import React from 'react';

const TabPanel = ({ children, value, index }) => {
  return (
    <div 
      role="tabpanel"
      hidden={value !== index} 
      className={`tab-panel ${value === index ? 'fade-in' : ''}`}
      style={{ 
        display: value === index ? 'block' : 'none',
      }}
    >
      {children}
    </div>
  );
};

export default TabPanel;
