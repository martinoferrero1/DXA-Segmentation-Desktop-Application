const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld("electronAPI", {
    getModelDirectories: () => ipcRenderer.invoke("get-model-directories"),
    getModelDescription: (dir) =>
        ipcRenderer.invoke("get-model-description", dir),
    selectDirectory: () => ipcRenderer.invoke("select-directory"),
    writeFile: (path, data) => ipcRenderer.invoke("fs:writeFile", path, data),
    minimize: () => ipcRenderer.send("window-minimize"),
    maximize: () => ipcRenderer.send("window-maximize"),
    close: () => ipcRenderer.send("window-close"),
});
