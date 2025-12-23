const fs = require("fs");

function safeDelete(targetPath) {
  if (fs.existsSync(targetPath)) {
    console.log(`🧹 Eliminando ${targetPath}...`);
    fs.rmSync(targetPath, { recursive: true, force: true });
  }
}

module.exports = { safeDelete };