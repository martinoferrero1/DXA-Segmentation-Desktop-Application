const { safeDelete } = require("./safe-delete.js");
const { execSync } = require("child_process");
const path = require("path");

// Rutas clave
const electronPath = path.resolve(__dirname, "../");
const distPath = path.join(electronPath, "dist");
const flaskServerPath = path.join(electronPath, "flask-server");

// Instalar dependencias
console.log("📦 Instalando dependencias de electron...");
execSync("npm install", { cwd: electronPath, stdio: "inherit" }); // se corre igual por las dudas aunque ya este, para cubrir casos donde quede algun node_modules viejo que se tenga que actualizar

// Eliminar build y flask-server previos si existen
safeDelete(distPath);
safeDelete(flaskServerPath);
