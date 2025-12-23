import { Fragment, useState, useRef } from "react";
import { Transition } from "@headlessui/react";
import { XMarkIcon, ArrowPathIcon } from "@heroicons/react/20/solid"; // Agrego el icono refresh
import PropTypes from "prop-types";
import { useModelSelector } from "../hooks/useModelSelector";
import SelectingCard from "./SelectingCard";

export default function ModelSelector({ onModelSelected }) {
    const {
        modelDirs,
        selectedDir,
        selectModel,
        getDescriptionForModel,
        reloadModels,
    } = useModelSelector();

    const [modalOpen, setModalOpen] = useState(false);
    const [hoveredModel, setHoveredModel] = useState(null);
    const [hoveredDescription, setHoveredDescription] = useState(null);
    const rightPanelRef = useRef(null);

    const openModal = async () => {
        setHoveredModel(null);
        setHoveredDescription(null);
        await reloadModels(); // recargo los modelos cada vez que abro el modal
        setModalOpen(true);
    };

    const handleSelect = async (dir) => {
        const modelName = dir || null; // cuando dir es "", se setea directamente con null
        await selectModel(modelName);
        onModelSelected(modelName);
        setModalOpen(false);
    };

    const handleMouseEnter = async (dir) => {
        setHoveredModel(dir);
        rightPanelRef.current?.scrollTo({ top: 0, behavior: "auto" });
        const desc = dir? await getDescriptionForModel(dir) : null; // si dir es "", entonces no interesa buscar la descripción porque es la opción de sin modelo
        setHoveredDescription(desc);
    };

    const handleRefreshClick = async () => {
        await reloadModels();
        setHoveredModel(null);
        setHoveredDescription(null);
    };

    return (
        <>
            <SelectingCard
                title="Elija su modelo"
                buttonText={selectedDir || "Sin modelo"}
                onButtonClick={openModal}
                indication="Click para ver/seleccionar modelos y sus descripciones"
            ></SelectingCard>

            <Transition
                show={modalOpen}
                as={Fragment}
                enter="transition ease-out duration-300"
                enterFrom="opacity-0 scale-95"
                enterTo="opacity-100 scale-100"
                leave="transition ease-in duration-200"
                leaveFrom="opacity-100 scale-100"
                leaveTo="opacity-0 scale-95"
            >
                <div
                    className="fixed inset-0 z-40 flex items-center justify-center bg-black/40 backdrop-blur-sm"
                    aria-modal="true"
                    role="dialog"
                    aria-labelledby="modal-title"
                >
                    <div
                        className="bg-white rounded-2xl shadow-2xl max-w-5xl w-full h-96 flex relative border border-gray-200 overflow-hidden"
                        onMouseLeave={() => {
                            setHoveredModel(null);
                            setHoveredDescription(null);
                        }}
                    >
                        <div className="absolute top-0 left-0 right-0 h-14 bg-white border-b border-gray-300 z-20 flex">
                            <div className="w-1/3 px-4 flex items-center border-r border-gray-200 relative">
                                <h3 className="text-xl font-bold bg-gradient-to-r from-sky-800 to-cyan-700 text-transparent bg-clip-text drop-shadow">
                                    Modelos
                                </h3>
                                <button
                                    onClick={handleRefreshClick}
                                    aria-label="Refrescar modelos"
                                    className="absolute right-2 top-1/2 -translate-y-1/2 p-1 rounded-md border border-sky-400 text-sky-600 hover:text-sky-800 hover:border-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-400 transition-colors"
                                >
                                    <ArrowPathIcon className="h-6 w-6" />
                                </button>
                            </div>
                            <div className="w-2/3 px-6 flex items-center">
                                <h4 className="text-xl font-bold bg-gradient-to-r from-sky-800 to-cyan-700 text-transparent bg-clip-text drop-shadow">
                                    Descripción
                                </h4>
                            </div>
                        </div>

                        <div className="w-1/3 pt-14 overflow-y-auto scrollbar-left border-r border-gray-200">
                            <ul>
                                {modelDirs.map((dir) => (
                                    <li
                                        key={dir}
                                        className={`font-semibold cursor-pointer p-3 hover:bg-sky-100 ${
                                            dir ? "text-black" : "text-red-700"
                                        } ${
                                            dir === selectedDir ||
                                            (!dir && selectedDir === null)
                                                ? "bg-sky-200 font-semibold"
                                                : ""
                                        }`}
                                        onMouseEnter={() =>
                                            handleMouseEnter(dir)
                                        }
                                        onClick={() => handleSelect(dir)}
                                    >
                                        {dir || "Sin modelo (por defecto)"}
                                    </li>
                                ))}
                            </ul>
                        </div>

                        <div
                            className="w-2/3 pt-14 overflow-y-auto p-6 scrollbar-right"
                            ref={rightPanelRef}
                        >
                            <div className="mt-4">
                                {hoveredModel ? (
                                    hoveredDescription ? (
                                        <ul className="space-y-2 pl-4">
                                            {Object.entries(
                                                hoveredDescription
                                            ).map(([key, value]) => (
                                                <li
                                                    key={key}
                                                    className="text-base tracking-wide"
                                                >
                                                    <span className="font-semibold text-black">
                                                        {key}
                                                    </span>
                                                    <span>:&nbsp;</span>
                                                    <span className="font-bold italic text-sky-900">
                                                        {value}
                                                    </span>
                                                </li>
                                            ))}
                                        </ul>
                                    ) : (
                                        <p className="text-gray-500 italic">
                                            Descripción para {hoveredModel} no
                                            disponible.
                                        </p>
                                    )
                                ) : (
                                    <p className="text-gray-500 italic">
                                        {hoveredModel == ""
                                            ? "No se utilizará ningún modelo para la segmentación."
                                            : "Aquí puede ver los detalles de cada modelo."}
                                    </p>
                                )}
                            </div>
                        </div>

                        <button
                            type="button"
                            className="absolute top-3 right-3 text-sky-800 hover:text-sky-950 bg-white border border-sky-400 hover:border-sky-600 focus:ring-2 focus:ring-sky-400 rounded-full p-1 shadow-md z-50 transition-colors"
                            onClick={() => setModalOpen(false)}
                            aria-label="Cerrar"
                            onMouseDown={(e) => e.preventDefault()}
                        >
                            <XMarkIcon className="h-6 w-6" />
                        </button>
                    </div>
                </div>
            </Transition>

            <style jsx>{`
                .scrollbar-left::-webkit-scrollbar,
                .scrollbar-right::-webkit-scrollbar {
                    width: 6px;
                }
                .scrollbar-left::-webkit-scrollbar-thumb {
                    background-color: #bae6fd;
                    border-radius: 3px;
                }
                .scrollbar-right::-webkit-scrollbar-thumb {
                    background-color: #7dd3fc;
                    border-radius: 3px;
                }
                .scrollbar-left,
                .scrollbar-right {
                    scrollbar-width: thin;
                    scrollbar-color: #bae6fd transparent;
                }
            `}</style>
        </>
    );
}

ModelSelector.propTypes = {
    onModelSelected: PropTypes.func.isRequired,
};
