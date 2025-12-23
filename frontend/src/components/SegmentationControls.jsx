import PropTypes from "prop-types";

export default function SegmentationControls({
    segmentationMode,
    onSegmentationModeChange,
    segmentationTypes,
    displayMode,
    onDisplayModeChange,
    displayTypes,
    segmentationFocusMode,
    onSegmentationFocusModeChange,
    segmentationFocusTypes,
    disabled = false,
}) {
    const baseButtonClasses = "px-2 py-1 rounded text-sm transition";

    const getButtonClass = (isActive) =>
        `${baseButtonClasses} ${
            isActive
                ? "bg-sky-500 text-white"
                : "bg-neutral-200 hover:bg-neutral-300"
        } ${
            disabled ? "opacity-50 cursor-not-allowed pointer-events-none" : ""
        }`;

    return (
        <div className="flex flex-col gap-2 mb-2">
            {/* Primera fila: segmentación */}
            <div className="flex gap-2 justify-center flex-wrap">
                {segmentationTypes.map((opt) => (
                    <button
                        key={opt}
                        className={getButtonClass(segmentationMode === opt)}
                        onClick={() => onSegmentationModeChange(opt)}
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        {opt}
                    </button>
                ))}
            </div>

            {/* Segunda fila: display */}
            <div className="flex gap-2 justify-center flex-wrap">
                {displayTypes.map((opt) => (
                    <button
                        key={opt}
                        className={getButtonClass(displayMode === opt)}
                        onClick={() => onDisplayModeChange(opt)}
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        {opt}
                    </button>
                ))}
            </div>

            {/* Tercera fila: focus */}
            <div className="flex gap-2 justify-center flex-wrap">
                {segmentationFocusTypes.map((opt) => (
                    <button
                        key={opt}
                        className={getButtonClass(
                            segmentationFocusMode === opt
                        )}
                        onClick={() => onSegmentationFocusModeChange(opt)}
                        onMouseDown={(e) => e.preventDefault()}
                    >
                        {opt}
                    </button>
                ))}
            </div>
        </div>
    );
}

SegmentationControls.propTypes = {
    segmentationMode: PropTypes.string.isRequired,
    onSegmentationModeChange: PropTypes.func.isRequired,
    segmentationTypes: PropTypes.arrayOf(PropTypes.string).isRequired,
    displayMode: PropTypes.string.isRequired,
    onDisplayModeChange: PropTypes.func.isRequired,
    displayTypes: PropTypes.arrayOf(PropTypes.string).isRequired,
    segmentationFocusMode: PropTypes.string.isRequired,
    onSegmentationFocusModeChange: PropTypes.func.isRequired,
    segmentationFocusTypes: PropTypes.arrayOf(PropTypes.string).isRequired,
    disabled: PropTypes.bool,
};
