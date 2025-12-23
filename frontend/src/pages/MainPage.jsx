import { useState } from "react";
import ModelSelector from "../components/ModelSelector";
import ImageUploader from "../components/ImageUploader";
import ImageSubmitter from "../components/ImageSubmitter";
import AnimatedTransition from "../components/AnimatedTransition";
import Layout from "../components/Layout";

export default function MainPage() {
    const [selectedModel, setSelectedModel] = useState(null);
    const [selectedDXAImage, setSelectedDXAImage] = useState(null);
    const [previewDXAImage, setPreviewDXAImage] = useState(null);
    const [selectedRoisImage, setSelectedRoisImage] = useState(null);
    const [previewRoisImage, setPreviewRoisImage] = useState(null);

    const handleModelSelected = (model) => {
        setSelectedModel(model);
        console.log("Selected model:", model);
    };

    const handleDXAImageSelected = ({ imageFile, previewImage }) => {
        setSelectedDXAImage(imageFile);
        console.log("Selected DXA image:", imageFile);
        setPreviewDXAImage(previewImage);
        console.log("Preview DXA image:", previewImage);
    };

    const handleRoisImageSelected = ({ imageFile, previewImage }) => {
        setSelectedRoisImage(imageFile);
        console.log("Selected ROIs image:", imageFile);
        setPreviewRoisImage(previewImage);
        console.log("Preview ROIs image:", previewImage);
    };

    const handleClearDXAImage = () => {
        setSelectedDXAImage(null);
        setPreviewDXAImage(null);
    };

    const handleClearRoisImage = () => {
        setSelectedRoisImage(null);
        setPreviewRoisImage(null);
    };

    return (
        <Layout>
            <div className="w-full relative p-6 shadow-lg overflow-hidden shadow-[0_0_70px_20px_rgba(0,0,0,0.5)]">
                <div className="absolute inset-0 bg-neutral-900/80 z-[-1]" />
                <div className="absolute inset-x-0 top-0 h-6 bg-gradient-to-b from-neutral-900/80 to-transparent z-[-1]" />
                <div className="absolute inset-x-0 bottom-0 h-6 bg-gradient-to-t from-neutral-900/80 to-transparent z-[-1]" />
                <div className="flex flex-col gap-12 pt-20 pb-12">
                    <ModelSelector
                        onModelSelected={handleModelSelected}
                    />
                    <ImageUploader
                        key={crypto.randomUUID()}
                        title="Cargue la imagen DXA a segmentar"
                        buttonText="-- Seleccioná la imagen DXA --"
                        indication="Solo imágenes .tif o .tiff"
                        onImageSelected={handleDXAImageSelected}
                    />
                    <AnimatedTransition>
                        <ImageUploader
                            key={crypto.randomUUID()}
                            title="Cargue la imagen ROIs asociada"
                            buttonText="-- Seleccioná la imagen ROIs --"
                            indication="Solo imágenes .tif o .tiff"
                            onImageSelected={handleRoisImageSelected}
                        />
                    </AnimatedTransition>
                </div>
            </div>
            <AnimatedTransition className="mt-16">
                <ImageSubmitter
                    selectedModel={selectedModel}
                    rawImageFile={selectedDXAImage}
                    rawImageBlob={previewDXAImage}
                    roisImageFile={selectedRoisImage}
                    roisImageBlob={previewRoisImage}
                    handleClearDXAImage={handleClearDXAImage}
                    handleClearRoisImage={handleClearRoisImage}
                />
            </AnimatedTransition>
        </Layout>
    );
}
