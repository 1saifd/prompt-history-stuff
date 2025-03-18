import pako from 'pako';

function encode64(data) {
  let r = "";
  for (let i = 0; i < data.length; i += 3) {
    if (i + 2 === data.length) {
      r += append3bytes(data.charCodeAt(i), data.charCodeAt(i + 1), 0);
    } else if (i + 1 === data.length) {
      r += append3bytes(data.charCodeAt(i), 0, 0);
    } else {
      r += append3bytes(data.charCodeAt(i), data.charCodeAt(i + 1), data.charCodeAt(i + 2));
    }
  }
  return r;
}

function append3bytes(b1, b2, b3) {
  const c1 = b1 >> 2;
  const c2 = ((b1 & 0x3) << 4) | (b2 >> 4);
  const c3 = ((b2 & 0xF) << 2) | (b3 >> 6);
  const c4 = b3 & 0x3F;
  let result = '';
  result += encode6bit(c1 & 0x3F);
  result += encode6bit(c2 & 0x3F);
  result += encode6bit(c3 & 0x3F);
  result += encode6bit(c4 & 0x3F);
  return result;
}

function encode6bit(b) {
  if (b < 10) return String.fromCharCode(48 + b);
  b -= 10;
  if (b < 26) return String.fromCharCode(65 + b);
  b -= 26;
  if (b < 26) return String.fromCharCode(97 + b);
  b -= 26;
  if (b === 0) return '-';
  if (b === 1) return '_';
  return '?';
}

/**
 * Converts JSON use case data to PlantUML syntax
 * @param {Object} data - The use case diagram data
 * @returns {string} - PlantUML syntax for the diagram
 */
export const jsonToPlantUml = (data) => {
  if (!data || !data.actors || !data.use_cases) {
    return '';
  }

  let plantUmlCode = `@startuml

skinparam monochrome true
skinparam shadowing false
skinparam linetype polyline
skinparam padding 10
skinparam defaultFontName sans-serif

skinparam usecase {
  BackgroundColor White
  BorderColor Black
  ArrowColor Black
  FontSize 14
  Stereotypefontsize 12
}

skinparam actor {
  BackgroundColor White
  BorderColor Black
  FontSize 14
}

skinparam rectangle {
  BackgroundColor transparent
  BorderColor Black
  FontSize 16
  BorderThickness 1
  Padding 20
}

skinparam arrow {
  Color Black
  FontColor Black
  Thickness 1
  Routing polyline
}

left to right direction

`;
  
  // Add actors with rectangles
  data.actors.forEach(actor => {
    plantUmlCode += `actor "${actor}" as ${actor.replace(/\s+/g, '')}\n`;
  });
  
  // Add use cases in a rectangle
  plantUmlCode += '\nrectangle "System" {\n';
  data.use_cases.forEach(useCase => {
    // Create safe IDs for use cases by removing spaces and special characters
    const useCaseId = useCase.replace(/[^a-zA-Z0-9]/g, '');
    plantUmlCode += `  usecase "${useCase}" as UC_${useCaseId}\n`;
  });
  plantUmlCode += '}\n\n';
  
  // Add relationships with clean formatting
  if (data.relationships) {
    data.relationships.forEach(rel => {
      if (rel.actor && rel.use_cases) {
        const actorId = rel.actor.replace(/\s+/g, '');
        rel.use_cases.forEach(useCase => {
          const useCaseId = useCase.replace(/[^a-zA-Z0-9]/g, '');
          plantUmlCode += `${actorId} --> UC_${useCaseId}\n`;
        });
      }
    });
  }
  
  plantUmlCode += '\n@enduml';
  return plantUmlCode;
};

/**
 * Encodes PlantUML syntax to be used in a URL
 * @param {string} plantUmlCode - The PlantUML syntax
 * @returns {string} - Encoded string for URL
 */
export const encodePlantUml = (plantUmlCode) => {
  // Simple encoding for PlantUML server
  // This is a basic implementation - for production, use proper deflate + base64 encoding
  return encodeURIComponent(plantUmlCode);
};

/**
 * Generates a URL for the PlantUML diagram
 * @param {string} plantUmlCode - The PlantUML syntax
 * @returns {string} - URL to the generated diagram
 */
export const getPlantUmlUrl = (plantUmlCode) => {
  try {
    // Compress the PlantUML code
    const deflated = pako.deflate(plantUmlCode, { level: 9 });
    
    // Convert compressed data to base64
    const b64encoded = encode64(String.fromCharCode.apply(null, deflated));
    
    // Check if the encoded string is too long (most browsers have URL length limits)
    if (b64encoded.length > 8192) {
      throw new Error('Diagram too complex. Please simplify the use cases.');
    }
    
    // Return the URL for the PlantUML server with ~1 prefix
    return `https://www.plantuml.com/plantuml/img/~1${b64encoded}`;
  } catch (error) {
    console.error('PlantUML encoding error:', error);
    throw new Error('Failed to generate diagram URL: ' + error.message);
  }
};
