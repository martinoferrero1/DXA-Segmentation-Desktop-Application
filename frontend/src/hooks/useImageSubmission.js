import { useState } from "react";

export default function useImageSubmission() {
    const [loading, setLoading] = useState(false);
    const [errorSegmenting, setErrorSegmenting] = useState(null);
    const [segmentedImages, setSegmentedImages] = useState(null);

    const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

    const submitImages = async (model, rawFile, roisFile) => {
        setLoading(true);
        setErrorSegmenting(null);
        setSegmentedImages(null);
        await delay(2000);

        try {
            const formData = new FormData();
            formData.append("raw", rawFile);
            formData.append("rois", roisFile);
            if (model) {
                formData.append("model_name", model);
            }

            const response = await fetch("http://localhost:5000/api/segment", {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                throw new Error("Error en la segmentación");
            }

            const data = await response.json();

            if (!data) {
                throw new Error("No se recibieron imágenes segmentadas");
            }

            setSegmentedImages(data);
        } catch (err) {
            console.error(err);
            setErrorSegmenting("No se pudo obtener las segmentaciones de la imagen");
        } finally {
            setLoading(false);
        }
    };

    const clearSegmentedImages = () => {
        setSegmentedImages(null);
        setErrorSegmenting(null);
    };

    // Enviar una sola imagen base64 para convertir y guardar como TIFF
    const downloadImage = async (base64Image, outputPath) => {
        try {
            const response = await fetch(
                "http://localhost:5000/api/get-tiff-to-download",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        base64: base64Image,
                    }),
                }
            );

            if (!response.ok) {
                throw new Error("Error al guardar la imagen como TIFF");
            }
            const buffer = await response.arrayBuffer();

            if (outputPath) {
                const res = await window.electronAPI.writeFile(
                    outputPath,
                    new Uint8Array(buffer)
                );
                if (!res.success) {
                    throw new Error(res.error || "Error al guardar la imagen en el disco");
                }
                return { success: true, msg: "Imagen guardada correctamente" };
            } else {
                return {
                    success: false,
                    msg: "No se pudo descargar la imagen",
                };
            }

        } catch (err) {
            console.error(err);
            return {success: false, msg: "No se pudo descargar la imagen"};
        }
    };

    // Descargar la imagen actual
    const downloadCurrentImage = async (image, name, outputPath, vertIndex=null) => {
        try {
            const path = vertIndex !== null ? `${outputPath}/${name}_V${vertIndex + 1}.tiff` : `${outputPath}/${name}.tiff`;
            const result = await downloadImage(image, path);
            if (!result.success) {
                throw new Error(result.msg);
            }
            return {success: true, msg: "Descarga de imagen actual exitosa"};
        }
        catch (err) {
            console.error(err);
            return {success: false, msg: "No se pudo descargar la imagen actual"};
        }
    }

    // Descargar todas las segmentaciones (maneja claves con arrays o imágenes únicas)
    const downloadAllImages = async (imagesDict, outputDirectory) => {
        try {
            let allDownloadsOK = true;
            for (const [key, value] of Object.entries(imagesDict)) {
                if (value != null) {
                    if (Array.isArray(value)) {
                        for (let i = 0; i < value.length; i++) {
                            const path = `${outputDirectory}/${key}_V${i + 1}.tiff`;
                            const result = await downloadImage(value[i], path);
                            if (!result.success)
                                allDownloadsOK = false;
                        }
                    } else {
                        const path = `${outputDirectory}/${key}.tiff`;
                        const result = await downloadImage(value, path);
                        if (!result.success)
                            allDownloadsOK = false;
                    }
                }
            }
            if (!allDownloadsOK) {
                throw new Error("Algunas imágenes no se pudieron descargar");
            }
            return {success: true, msg: "Descarga de todas las imágenes exitosa"};
        } catch (err) {
            console.error(err);
            return {success: false, msg: "Hubo segmentaciones que no pudieron descargarse"};
        }
    };

    return {
        submitImages,
        clearSegmentedImages,
        downloadCurrentImage,
        downloadAllImages,
        loading,
        errorSegmenting,
        segmentedImages,
    };
}
