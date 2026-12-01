// Sample 4 - The health check is configured for "port + 1" but nothing answers there. Why?
// Run: PORT=8080 node serverPort.js
const port = process.env.PORT || 3000;          // environment variables are always strings
const healthPort = port + 1;
console.log(`app port=${port}  health port=${healthPort}  (type of port: ${typeof port})`);
