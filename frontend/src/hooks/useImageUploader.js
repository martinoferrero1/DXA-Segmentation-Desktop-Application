import { useState } from "react";

export default function useImageUploader(onImageSelected) {
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleImageChange = async (e) => {
        const file = e.target.files[0];

        if (!file) {
            onImageSelected(null);
            return;
        }

        setLoading(true);
        setError(null);

        try {
            const formData = new FormData();
            formData.append("image", file);

            const response = await fetch("http://localhost:5000/api/convert", {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                throw new Error("Error al convertir la imagen");
            }

            const blob = await response.blob();

            onImageSelected({ imageFile: file, previewImage: blob });
        } catch (err) {
            console.error(err);
            setError("No se pudo cargar la imagen");
        } finally {
            setLoading(false);
        }
    };

    return {
        handleImageChange,
        loading,
        error,
    };
}
