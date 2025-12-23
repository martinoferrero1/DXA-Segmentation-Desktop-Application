const { safeDelete } = require("./safe-delete.js");
const { execSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const os = require("os");

// Detectar si es Windows
const isWin = os.platform() === "win32";

// Rutas clave
const backendPath = path.resolve(__dirname, "../../backend/src");
const distPath = path.resolve(backendPath, "dist");
const venvPath = path.join(backendPath, "../", "venv");
const requirementsPath = path.join(backendPath, "../", "requirements.txt");
const executableName = isWin ? "app.exe" : "app";

// Python dentro del entorno virtual
const pythonBin = isWin
  ? path.join(venvPath, "Scripts", "python.exe")
  : path.join(venvPath, "bin", "python");

// Función para detectar comando python disponible en sistema
function findPythonCommand() {
  try {
    execSync("python --version", { stdio: "ignore" });
    return "python";
  } catch {
    try {
      execSync("python3 --version", { stdio: "ignore" });
      return "python3";
    } catch {
      console.error(
        "❌ No se encontró Python instalado (ni python ni python3). Instalalo y asegurate que esté en el PATH."
      );
      process.exit(1);
    }
  }
}

const pythonCmd = findPythonCommand();

// Crear entorno virtual si no existe
if (!fs.existsSync(pythonBin)) {
  console.log("📦 Creando entorno virtual...");
  execSync(`${pythonCmd} -m venv venv --upgrade-deps`, {
    cwd: path.join(venvPath, "../"),
    stdio: "inherit",
  });
}

// Instalar dependencias
console.log("📥 Instalando dependencias del backend...");
execSync(`${pythonBin} -m pip install --upgrade pip`, { stdio: "inherit" });
execSync(`${pythonBin} -m pip install pyinstaller`, { stdio: "inherit" }); // pyinstaller se instala por separado ya que no es necesario para el backend como tal (solo para empaquetarlo)
execSync(`${pythonBin} -m pip install -r "${requirementsPath}"`, {
  cwd: backendPath,
  stdio: "inherit",
});

// Verificar PyInstaller
try {
  execSync(`${pythonBin} -m PyInstaller --version`, { stdio: "ignore" });
} catch (err) {
  console.error("❌ ERROR: PyInstaller no está instalado correctamente.");
  process.exit(1);
}

// Limpiar dist/, build/ y .spec
const buildFolder = path.join(backendPath, "build");
const specFile = path.join(backendPath, "app.spec");

safeDelete(distPath);
safeDelete(buildFolder);
safeDelete(specFile);

// Ejecutar PyInstaller
console.log("🔧 Compilando backend con PyInstaller...");
const pyInstallerCommand = isWin
  ? `${pythonBin} -m PyInstaller app.py --onefile --add-data "dxa_segmentation/models;dxa_segmentation/models"`
  : `${pythonBin} -m PyInstaller app.py --onefile --add-data "dxa_segmentation/models:dxa_segmentation/models"`;

execSync(pyInstallerCommand, {
  cwd: backendPath,
  stdio: "inherit",
});

// Crear carpeta flask-server si no existe
const flaskServerPath = path.resolve(__dirname, "../flask-server");
if (!fs.existsSync(flaskServerPath)) {
  fs.mkdirSync(flaskServerPath, { recursive: true });
  console.log("📁 Carpeta flask-server creada.");
}

// Copiar ejecutable generado
const from = path.join(distPath, executableName);
const to = path.join(flaskServerPath, executableName);

fs.copyFileSync(from, to);
console.log(`✅ Ejecutable copiado a flask-server/${executableName}`);
