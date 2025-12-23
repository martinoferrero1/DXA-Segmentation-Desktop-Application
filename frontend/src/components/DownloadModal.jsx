import PropTypes from "prop-types";
import { FolderIcon } from "@heroicons/react/24/outline";

export default function DownloadModal({
    hasCurrentImage,
    savePath,
    onChangePath,
    onClose,
    onDownloadCurrent,
    onDownloadAll,
}) {
    const handleSelectFolder = async () => {
        try {
            const selectedPath = await window.electronAPI.selectDirectory();
            if (selectedPath) onChangePath(selectedPath);
        } catch (error) {
            console.error("Error al seleccionar carpeta:", error);
            alert("No se pudo seleccionar la carpeta");
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-2xl shadow-lg p-6 w-96">
                <h2 className="text-xl font-semibold mb-4 text-center">
                    Descargar Segmentación
                </h2>

                <div className="flex items-center border border-gray-300 rounded-md overflow-hidden focus-within:ring-2 focus-within:ring-sky-500 mb-4">
                    <input
                        type="text"
                        placeholder="Ruta de guardado"
                        value={savePath}
                        onChange={(e) => onChangePath(e.target.value)}
                        className="flex-grow px-4 py-2 outline-none"
                    />
                    <div className="border-l border-gray-300 h-6" />
                    <button
                        onClick={handleSelectFolder}
                        className="p-2 hover:bg-gray-100"
                        title="Seleccionar carpeta"
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        <FolderIcon className="w-5 h-5 text-gray-600" />
                    </button>
                </div>

                <div className="flex justify-between gap-2">
                    <button
                        onClick={onDownloadCurrent}
                        disabled={!savePath || !hasCurrentImage}
                        className={`flex-1 px-4 py-2 rounded-md text-white ${
                            savePath && hasCurrentImage
                                ? "bg-sky-500 hover:bg-sky-600"
                                : "bg-gray-300 cursor-not-allowed"
                        }`}
                        type="button"
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        Descargar actual
                    </button>
                    <button
                        onClick={onDownloadAll}
                        disabled={!savePath}
                        className={`flex-1 px-4 py-2 rounded-md text-white ${
                            savePath
                                ? "bg-sky-500 hover:bg-sky-600"
                                : "bg-gray-300 cursor-not-allowed"
                        }`}
                        type="button"
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        Descargar todo
                    </button>
                </div>

                <button
                    onClick={onClose}
                    className="mt-4 w-full text-sm text-gray-500 hover:text-gray-700"
                    type="button"
                    onMouseDown={(e) => e.preventDefault()}
                >
                    Cancelar
                </button>
            </div>
        </div>
    );
}

DownloadModal.propTypes = {
    savePath: PropTypes.string.isRequired,
    onChangePath: PropTypes.func.isRequired,
    onClose: PropTypes.func.isRequired,
    onDownloadCurrent: PropTypes.func.isRequired,
    onDownloadAll: PropTypes.func.isRequired,
};
