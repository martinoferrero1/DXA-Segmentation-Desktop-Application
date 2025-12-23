import { useState } from "react";

export function useModelSelector() {
    const [modelDirs, setModelDirs] = useState([]);
    const [selectedDir, setSelectedDir] = useState(null);

    const reloadModels = async () => {
        try {
            const dirs = await window.electronAPI.getModelDirectories();
            setModelDirs(["", ...dirs]);
        }
        catch (error) {
            console.error("Failed to reload model directories:", error);
            setModelDirs([]);
        }
    };

    const selectModel = async (dir) => {
        setSelectedDir(dir);
    };

    const getDescriptionForModel = async (dir) => {
        try {
            const descObject = await window.electronAPI.getModelDescription(
                dir
            );
            if (!descObject) return null;

            const transform = (text) =>
                text
                    .toString()
                    .replace(/_/g, " ")
                    .replace(
                        /\w\S*/g,
                        (word) =>
                            word.charAt(0).toUpperCase() +
                            word.slice(1).toLowerCase()
                    );

            const transformed = Object.entries(descObject).reduce(
                (acc, [key, value]) => {
                    const newKey = transform(key);
                    let newValue;

                    if (value === true) {
                        newValue = "Yes";
                    } else if (value === false) {
                        newValue = "No";
                    } else {
                        newValue = transform(value);
                    }

                    acc[newKey] = newValue;
                    return acc;
                },
                {}
            );

            return transformed;
        } catch {
            return null;
        }
    };
    

    return {
        modelDirs,
        selectedDir,
        selectModel,
        getDescriptionForModel,
        reloadModels,
    };
}
