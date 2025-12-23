import { useState } from "react";
import PropTypes from "prop-types";
import { TrashIcon } from "@heroicons/react/24/solid";

export default function ImageCard({
    imageSrc,
    label,
    fallbackText,
    onDelete,
    className,
    deletePosition = "left",
}) {
    const [loaded, setLoaded] = useState(false);

    const positionClass =
        deletePosition === "right" ? "right-[-20px]" : "left-[-20px]";

    return (
        <div className="relative inline-block align-top">
            <div
                className={`
          relative w-fit h-fit max-w-[350px] max-h-[400px] border-2 border-neutral-300 
          bg-neutral-100 rounded-2xl shadow-md p-2 flex items-center justify-center 
          transition-all duration-300 ease-in-out
          ${!imageSrc ? "min-w-[300px] min-h-[350px]" : ""}
        `}
            >
                {imageSrc ? (
                    <img
                        src={imageSrc}
                        alt={label}
                        onLoad={() => setLoaded(true)}
                        className={`
              object-contain max-w-full max-h-full transition-opacity duration-500
              ${loaded ? "opacity-100" : "opacity-0"} 
              ${className || ""}
            `}
                    />
                ) : (
                    <div className="w-full h-full flex items-center justify-center">
                        <span className="text-sm text-neutral-500 text-center px-4">
                            {fallbackText}
                        </span>
                    </div>
                )}

                {imageSrc && (
                    <button
                        className={`absolute -top-3 ${positionClass} z-10 rounded-full p-1 border border-neutral-300 shadow-md hover:bg-red-100 cursor-pointer`}
                        onClick={onDelete}
                        title="Eliminar imagen"
                        tabIndex={-1}
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        <TrashIcon className="w-4 h-4 text-red-700" />
                    </button>
                )}
            </div>
        </div>
    );
}

ImageCard.propTypes = {
    imageSrc: PropTypes.string,
    label: PropTypes.string.isRequired,
    fallbackText: PropTypes.string,
    onDelete: PropTypes.func,
    className: PropTypes.string,
    deletePosition: PropTypes.oneOf(["left", "right"]),
};
