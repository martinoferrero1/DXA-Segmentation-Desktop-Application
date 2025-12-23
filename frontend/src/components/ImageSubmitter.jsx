import { useEffect, useState } from "react";
import useImageSubmission from "../hooks/useImageSubmission";
import { ArrowRightIcon } from "@heroicons/react/24/solid";
import { Bars3Icon, ArrowDownTrayIcon } from "@heroicons/react/24/outline";
import CircularProgress from "@mui/material/CircularProgress";
import PropTypes from "prop-types";

import ImageCard from "./ImageCard";
import SegmentationControls from "./SegmentationControls";
import DownloadModal from "./DownloadModal";

export default function ImageSubmitter({
    selectedModel,
    rawImageFile,
    rawImageBlob,
    roisImageFile,
    roisImageBlob,
    handleClearDXAImage,
    handleClearRoisImage,
}) {
    const {
        submitImages,
        clearSegmentedImages,
        downloadCurrentImage,
        downloadAllImages,
        loading,
        errorSegmenting,
        segmentedImages,
    } = useImageSubmission();

    const [canSubmit, setCanSubmit] = useState(false);
    const [rawPreviewURL, setRawPreviewURL] = useState(null);
    const [roisPreviewURL, setRoisPreviewURL] = useState(null);

    const [segmentationMode, setSegmentationMode] = useState("ORIGINAL");
    const [displayMode, setDisplayMode] = useState("NORMAL");
    const [segmentationFocusMode, setSegmentationFocusMode] =
        useState("COMPLETE");
    const [showGridsMode, setShowGridsMode] = useState(false);
    const [selectedVertebraIndex, setSelectedVertebraIndex] = useState(0);
    const [currentKey, setCurrentKey] = useState(null);
    const [showDownloadModal, setShowDownloadModal] = useState(false);
    const [savePath, setSavePath] = useState("");
    const [toastMessage, setToastMessage] = useState(null);

    const segmentationTypes = ["ORIGINAL", "CLASSIC", "ROIS", "MODEL"];
    const displayTypes = ["NORMAL", "HEATMAP", "BINARY"];
    const segmentationFocusTypes = ["COMPLETE", "VERTS"];

    const hasSegmentationSet = !!(currentKey && segmentedImages?.[currentKey]);

    const resetControlsToDefaults = () => {
        setSegmentationMode("ORIGINAL");
        setDisplayMode("NORMAL");
        setSegmentationFocusMode("COMPLETE");
        setShowGridsMode(false);
        setSelectedVertebraIndex(0);
        setCurrentKey(null);
    };

    useEffect(() => {
        if (rawImageBlob) {
            setRawPreviewURL(URL.createObjectURL(rawImageBlob));
        } else {
            setRawPreviewURL(null);
        }

        if (roisImageBlob) {
            setRoisPreviewURL(URL.createObjectURL(roisImageBlob));
        } else {
            setRoisPreviewURL(null);
        }
        clearSegmentedImages();
        setCanSubmit(!!(rawImageFile && roisImageFile));
    }, [rawImageFile, rawImageBlob, roisImageFile, roisImageBlob]);

    useEffect(() => {
        if (segmentedImages && Object.keys(segmentedImages).length > 0) {
            resetControlsToDefaults();
        }
    }, [segmentedImages]);

    useEffect(() => {
        if (toastMessage) {
            const timer = setTimeout(() => setToastMessage(null), 3000);
            return () => clearTimeout(timer);
        }
    }, [toastMessage]);
    
    useEffect(() => {
        if (!segmentedImages || Object.keys(segmentedImages).length === 0)
            return;

        const keyBase = `${segmentationMode}_${displayMode}_${segmentationFocusMode}`;
        const fullKey =
            segmentationFocusMode === "COMPLETE" && showGridsMode
                ? `${keyBase}_GRIDS`
                : keyBase;

        if (segmentationFocusMode === "VERTS") {
            const imageArray = segmentedImages[fullKey];
            if (
                Array.isArray(imageArray) &&
                imageArray[selectedVertebraIndex]
            ) {
                setCurrentKey(fullKey);
            } else {
                setCurrentKey(null);
            }
        } else {
            if (segmentedImages[fullKey]) {
                setCurrentKey(fullKey);
            } else {
                setCurrentKey(null);
            }
        }
    }, [
        segmentationMode,
        displayMode,
        segmentationFocusMode,
        showGridsMode,
        selectedVertebraIndex,
        segmentedImages,
    ]);

    const handleSubmit = () => {
        if (canSubmit && rawImageFile && roisImageFile) {
            resetControlsToDefaults();
            submitImages(selectedModel, rawImageFile, roisImageFile);
        }
    };

    const handleClear = (clearOriginalImage) => {
        if (clearOriginalImage) {
            clearOriginalImage();
        }
        clearSegmentedImages();
        resetControlsToDefaults();
    };

    const handleToggleGrids = () => {
        if (segmentationFocusMode === "COMPLETE") {
            setShowGridsMode((prev) => !prev);
        }
    };

    const handleToastMessage = (success, msg) => {
        if (success !== false) {
            setToastMessage({
                type: "success",
                text: msg || "Descarga exitosa",
            });
        } else {
            setToastMessage({
                type: "error",
                text: msg || "Descarga fallida",
            });
        }
    };

    const handleDownloadCurrent = async () => {
        setShowDownloadModal(false);
        if (!hasSegmentationSet || !savePath) return;
        const currentImage = getCurrentImage();
        if (currentImage) {
            // siempre deberia poder obtenerse ya que sino no se puede hacer click en descargar la imagen actual en el modal de descarga, pero es por seguridad
            const imageName = currentKey || "segmented_image";
            let vertIndex = null;
            if (segmentationFocusMode === "VERTS")
                vertIndex = selectedVertebraIndex;
            const {success, msg} = await downloadCurrentImage(currentImage, imageName, savePath, vertIndex);
            handleToastMessage(success, msg);
        }
    };

    const handleDownloadAll = async () => {
        setShowDownloadModal(false);
        if (!segmentedImages || !savePath) return;
        const { success, msg } = await downloadAllImages(segmentedImages, savePath);
        handleToastMessage(success, msg);
    };

    const getCurrentImage = () => {
        if (!segmentedImages || !currentKey) return null;
        if (segmentationFocusMode === "VERTS") {
            return segmentedImages[currentKey]?.[selectedVertebraIndex] || null;
        }
        return segmentedImages[currentKey] || null;
    }

    const vertebraButtons = (
        <div className="flex justify-center gap-2 mt-2">
            {[1, 2, 3, 4].map((num, index) => (
                <button
                    key={index}
                    className={`w-8 h-8 rounded-full text-sm flex items-center justify-center transition ${
                        selectedVertebraIndex === index
                            ? "bg-sky-500 text-white"
                            : "bg-neutral-300 hover:bg-neutral-400"
                    }`}
                    onClick={() => setSelectedVertebraIndex(index)}
                    onMouseDown={(e) => e.preventDefault()}
                >
                    {num}
                </button>
            ))}
        </div>
    );

    return (
        <div className="flex items-center justify-center gap-16">
            <div className="flex flex-col gap-16">
                <ImageCard
                    imageSrc={rawPreviewURL}
                    label="DXA Raw"
                    fallbackText="Por favor cargue una imagen DXA"
                    onDelete={() => handleClear(handleClearDXAImage)}
                />
                <ImageCard
                    imageSrc={roisPreviewURL}
                    label="ROIs"
                    fallbackText="Por favor cargue una imagen ROIs"
                    onDelete={() => handleClear(handleClearRoisImage)}
                />
            </div>

            <div className="flex flex-col items-center justify-center gap-4">
                <button
                    onClick={handleSubmit}
                    disabled={!canSubmit || loading}
                    className={`transition duration-300 p-4 rounded-full ${
                        canSubmit && !loading
                            ? "bg-sky-400 hover:bg-sky-500 cursor-pointer shadow-lg"
                            : "bg-neutral-300 cursor-not-allowed"
                    }`}
                    title={
                        canSubmit
                            ? "Segmentar imagen"
                            : "Cargá ambas imágenes para habilitar"
                    }
                >
                    <ArrowRightIcon className="w-8 h-8 text-white" />
                </button>
                <div className="h-5 flex justify-center items-center">
                    {loading && (
                        <CircularProgress size={16} sx={{ color: "white" }} />
                    )}
                </div>
            </div>

            <div className="flex flex-col items-center gap-8 relative">
                <SegmentationControls
                    segmentationMode={segmentationMode}
                    onSegmentationModeChange={setSegmentationMode}
                    segmentationTypes={segmentationTypes}
                    displayMode={displayMode}
                    onDisplayModeChange={setDisplayMode}
                    displayTypes={displayTypes}
                    segmentationFocusMode={segmentationFocusMode}
                    onSegmentationFocusModeChange={setSegmentationFocusMode}
                    segmentationFocusTypes={segmentationFocusTypes}
                    disabled={!segmentedImages}
                />

                <div className="relative inline-block">
                    <ImageCard
                        imageSrc={getCurrentImage()}
                        label={`Segmentation: ${currentKey || "N/A"}`}
                        fallbackText={
                            errorSegmenting ? (
                                <p className="text-red-500 text-sm mt-2">
                                    {errorSegmenting}
                                </p>
                            ) : segmentedImages ? (
                                "Segmentación no disponible"
                            ) : (
                                "Las imágenes segmentadas aparecerán aquí"
                            )
                        }
                        onDelete={() => handleClear()}
                        deletePosition="right"
                    />

                    {segmentedImages && (
                        <button
                            onClick={handleToggleGrids}
                            disabled={segmentationFocusMode !== "COMPLETE"}
                            className={`absolute right-[-2.5rem] top-1/2 -translate-y-1/2 p-1 rounded-full border ${
                                segmentationFocusMode !== "COMPLETE"
                                    ? "cursor-not-allowed text-neutral-400 border-neutral-300"
                                    : showGridsMode
                                    ? "bg-sky-500 text-white border-sky-500"
                                    : "bg-white text-gray-600 hover:bg-gray-100 border-gray-300"
                            } shadow transition`}
                            title="Mostrar/ocultar grillas"
                            onMouseDown={(e) => e.preventDefault()}
                        >
                            <Bars3Icon className="w-5 h-5" />
                        </button>
                    )}

                    {hasSegmentationSet &&
                        segmentationFocusMode === "VERTS" && (
                            <div className="absolute bottom-[-3rem] left-1/2 -translate-x-1/2">
                                {vertebraButtons}
                            </div>
                        )}

                    {segmentedImages && (
                        <button
                            onClick={() => setShowDownloadModal(true)}
                            title="Descargar"
                            className={`absolute right-[-2.5rem] bottom-0 p-1 rounded-full border bg-white shadow text-gray-700 
                            ${
                                !segmentedImages
                                    ? "cursor-not-allowed opacity-50"
                                    : "hover:bg-gray-100"
                            }`}
                            style={{ width: 32, height: 32 }}
                            onMouseDown={(e) => e.preventDefault()}
                            disabled={!segmentedImages}
                        >
                            <ArrowDownTrayIcon className="w-5 h-5" />
                        </button>
                    )}
                </div>
            </div>

            {showDownloadModal && (
                <DownloadModal
                    hasCurrentImage={!!getCurrentImage()}
                    savePath={savePath}
                    onChangePath={setSavePath}
                    onClose={() => setShowDownloadModal(false)}
                    onDownloadCurrent={handleDownloadCurrent}
                    onDownloadAll={handleDownloadAll}
                />
            )}

            {toastMessage && (
                <div
                    className={`fixed top-6 left-1/2 transform -translate-x-1/2 px-6 py-3 rounded shadow-lg text-white text-sm transition-opacity duration-500 z-50
                    ${
                        toastMessage.type === "error"
                            ? "bg-red-500"
                            : "bg-green-500"
                    }`}
                >
                    {toastMessage.text}
                </div>
            )}
        </div>
    );
}

ImageSubmitter.propTypes = {
    selectedModel: PropTypes.string,
    rawImageFile: PropTypes.instanceOf(File),
    rawImageBlob: PropTypes.instanceOf(Blob),
    roisImageFile: PropTypes.instanceOf(File),
    roisImageBlob: PropTypes.instanceOf(Blob),
    handleClearDXAImage: PropTypes.func.isRequired,
    handleClearRoisImage: PropTypes.func.isRequired,
};
