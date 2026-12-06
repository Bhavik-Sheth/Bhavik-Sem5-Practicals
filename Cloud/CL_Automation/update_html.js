const fs = require('fs');
let c = fs.readFileSync('static-website/index.html', 'utf8');
c = c.replaceAll('bgcolor="aquamarine"', 'bgcolor="gainsboro"');
c = c.replaceAll('bgcolor="orange"', 'bgcolor="cornsilk"');
fs.writeFileSync('static-website/index.html', c, 'utf8');
fs.writeFileSync('C:/Users/BHAVIK~1/AppData/Local/Temp/index.html', c, 'utf8');
console.log('Updated index.html successfully!');
