const { app, BrowserWindow, ipcMain, dialog } = require("electron");
const path = require("path");
const fs = require("fs");
const { spawn } = require("child_process");
const http = require("http");
const kill = require("tree-kill");

let flaskProcess;
const isDev = !app.isPackaged;
console.log("isPackaged:", app.isPackaged);
console.log("isDev:", isDev);
const isWin = process.platform === "win32";

// Esperar a que Flask esté listo
function waitForFlaskReady(retries = 100, interval = 500) {
  // si despues de 100 intentos (con intervalos de 500 ms) no responde, se considera que falló y no inicia la app
  return new Promise((resolve, reject) => {
    const check = () => {
      http
        .get("http://localhost:5000/api/health", (res) => {
          if (res.statusCode === 200) {
            resolve();
          } else {
            retry();
          }
        })
        .on("error", retry);
    };

    const retry = () => {
      if (--retries <= 0) {
        reject(new Error("Flask no respondió a tiempo"));
      } else {
        setTimeout(check, interval);
      }
    };

    check();
  });
}

// Iniciar backend Flask
function startFlask() {
  const backendFileName = isWin ? "app.exe" : "app";

  const flaskPath = isDev
    ? path.join(__dirname, "..", "backend", "dist", backendFileName)
    : path.join(process.resourcesPath, "flask-server", backendFileName);

  console.log("Iniciando Flask desde:", flaskPath);

  flaskProcess = spawn(flaskPath, [], {
    env: {
      ...process.env,
      DEBUG: "False",
      HOST: "127.0.0.1",
      PORT: "5000",
    },
  });

  flaskProcess.stdout.on("data", (data) => {
    console.log(`[FLASK] ${data.toString()}`);
  });

  flaskProcess.stderr.on("data", (data) => {
    console.error(`[FLASK ERROR] ${data.toString()}`);
  });

  flaskProcess.on("close", (code) => {
    console.log(`[FLASK] Finalizó con código ${code}`);
  });
}

// Cierre robusto del backend
function killFlask() {
  if (flaskProcess && flaskProcess.pid) {
    console.log("🛑 Terminando Flask con tree-kill...");
    kill(flaskProcess.pid, "SIGTERM", (err) => {
      if (err) {
        console.error("Error al cerrar Flask:", err);
      } else {
        console.log("✅ Flask terminado correctamente");
      }
    });
  } else {
    console.log("⚠️ No hay proceso Flask activo para matar");
  }
}

// Crear ventana principal
function createWindow() {
  const win = new BrowserWindow({
    width: 800,
    height: 600,
    frame: isDev, // solo se muestra la barra nativa en desarrollo
    titleBarStyle: isDev ? "default" : "hidden", // esta barra se oculta en produccion
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  win.on("close", () => {
    console.log("Ventana cerrada -> terminando Flask...");
    killFlask();
  });

  if (isDev) {
    win.loadURL("http://localhost:5173");
    win.webContents.openDevTools();
  } else {
    win.loadFile(path.join(process.resourcesPath, "frontend", "index.html"));
  }
}

// Inicializar app
app.whenReady().then(async () => {
  if (!isDev) {
    startFlask();
    try {
      await waitForFlaskReady();
      console.log("✅ Flask backend listo");
      createWindow();
    } catch (err) {
      console.error("❌ Flask no respondió a tiempo:", err);
      dialog.showErrorBox(
        "Error al iniciar",
        "El backend no respondió. Se cerrará la aplicación."
      );
      app.quit();
    }
  } else {
    createWindow();
  }

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

// Eventos de cierre
app.on("before-quit", killFlask);
app.on("window-all-closed", () => {
  killFlask();
  if (process.platform !== "darwin") app.quit();
});
process.on("exit", killFlask);
process.on("SIGINT", () => {
  killFlask();
  process.exit();
});
process.on("SIGTERM", () => {
  killFlask();
  process.exit();
});

// --- IPC HANDLERS ---

ipcMain.handle("get-model-directories", async () => {
  const response = await fetch("http://localhost:5000/api/get-models");
  if (!response.ok) {
    throw new Error(`Error fetching models list: ${response.statusText}`);
  }

  const data = await response.json();

  if (!data.models || !Array.isArray(data.models)) {
    throw new Error("Invalid response format: expected 'models' array");
  }

  return data.models.sort((a, b) =>
    a.localeCompare(b, undefined, { numeric: true, sensitivity: "base" })
  );
});

ipcMain.handle("get-model-description", async (event, dirName) => {
  try {
    const response = await fetch(
      `http://localhost:5000/api/get-model-config/${encodeURIComponent(
        dirName
      )}`
    );

    if (!response.ok) {
      throw new Error(
        `Error fetching model description: ${response.statusText}`
      );
    }

    const json = await response.json();
    if (!json || Object.keys(json).length === 0) {
      return null;
    }

    return json;
  } catch (error) {
    console.error("Error fetching model description from API:", error);
    return null;
  }
});

ipcMain.handle("select-directory", async () => {
  const result = await dialog.showOpenDialog({
    properties: ["openDirectory"],
  });

  if (result.canceled || result.filePaths.length === 0) {
    return null;
  }

  return result.filePaths[0];
});

ipcMain.handle("fs:writeFile", async (event, filePath, data) => {
  try {
    await fs.promises.writeFile(filePath, data);
    return { success: true };
  } catch (error) {
    console.error(error);
    return { success: false, error: error.message };
  }
});

ipcMain.on("window-minimize", () => {
  const win = BrowserWindow.getFocusedWindow();
  if (win) win.minimize();
});

ipcMain.on("window-maximize", () => {
  const win = BrowserWindow.getFocusedWindow();
  if (win) {
    if (win.isMaximized()) {
      win.unmaximize();
    } else {
      win.maximize();
    }
  }
});

ipcMain.on("window-close", () => {
  const win = BrowserWindow.getFocusedWindow();
  if (win) win.close();
});
