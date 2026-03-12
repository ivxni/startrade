/**
 * Script to convert className to CSS Modules format
 * Converts: className="my-class" → className={styles.myClass}
 */

const fs = require('fs');
const path = require('path');

function kebabToCamel(str) {
  return str.replace(/-([a-z])/g, (g) => g[1].toUpperCase());
}

function convertFile(filePath) {
  let content = fs.readFileSync(filePath, 'utf8');
  
  // Convert simple className="something"
  content = content.replace(/className="([a-z-]+)"/g, (match, className) => {
    const camelCase = kebabToCamel(className);
    return `className={styles.${camelCase}}`;
  });
  
  // Convert template literals with conditions
  // className={`class ${condition ? 'active' : 'inactive'}`}
  content = content.replace(/className=\{`([a-z-]+)([^`]*)`\}/g, (match, baseClass, rest) => {
    const baseCamel = kebabToCamel(baseClass);
    
    // Replace all class names in the rest of the string
    const updatedRest = rest.replace(/([a-z-]+)/g, (m) => {
      if (m === 'true' || m === 'false') return m;
      return kebabToCamel(m);
    });
    
    return `className={\`\${styles.${baseCamel}}${updatedRest}\`}`;
  });
  
  fs.writeFileSync(filePath, content, 'utf8');
  console.log(`✅ Converted: ${filePath}`);
}

// Convert all JSX files in components folder
const componentsDir = path.join(__dirname, 'src', 'components');
const files = fs.readdirSync(componentsDir).filter(f => f.endsWith('.jsx'));

files.forEach(file => {
  const filePath = path.join(componentsDir, file);
  convertFile(filePath);
});

console.log('\n🎉 All files converted to CSS Modules!');

