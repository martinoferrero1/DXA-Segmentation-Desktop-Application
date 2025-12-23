const { safeDelete } = require("./safe-delete.js");
const { execSync } = require("child_process");
const fs = require("fs");
const path = require("path");

// Rutas clave
const frontendPath = path.resolve(__dirname, "../../frontend");
const distPath = path.join(frontendPath, "dist");

// Instalar dependencias
console.log("📦 Instalando dependencias del frontend...");
execSync("npm install", { cwd: frontendPath, stdio: "inherit" }); // se corre igual por las dudas aunque ya este, para cubrir casos donde quede algun node_modules viejo que se tenga que actualizar

// Eliminar build previo si existe
safeDelete(distPath);

// Ejecutar Vite build
console.log("🚀 Compilando frontend con Vite...");
execSync("npm run build", { cwd: frontendPath, stdio: "inherit" });

console.log("✅ Frontend compilado correctamente.");
