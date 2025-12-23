import React, { useRef } from "react";
import PropTypes from "prop-types";
import useImageUploader from "../hooks/useImageUploader";
import SelectingCard from "./SelectingCard";
import CircularProgress from "@mui/material/CircularProgress";

export default function ImageUploader({
    title,
    buttonText,
    indication,
    onImageSelected,
}) {
    const { handleImageChange, loading, error } =
        useImageUploader(onImageSelected);
    const fileInputRef = useRef(null);

    const handleClick = () => {
        fileInputRef.current?.click();
    };

    return (
        <SelectingCard
            title={title}
            buttonText={buttonText}
            onButtonClick={handleClick}
            indication={indication}
        >
            <input
                type="file"
                accept=".tif,.tiff"
                onChange={handleImageChange}
                ref={fileInputRef}
                className="hidden"
            />
            {loading && (
                <div className="flex justify-center">
                    <CircularProgress
                        size={16}
                    />
                </div>
            )}
            {error && (
                <p className="text-center text-sm text-red-500 font-semibold">
                    Error: {error}
                </p>
            )}
        </SelectingCard>
    );
}

ImageUploader.propTypes = {
    title: PropTypes.string.isRequired,
    buttonText: PropTypes.string.isRequired,
    indication: PropTypes.string,
    onImageSelected: PropTypes.func.isRequired,
};

