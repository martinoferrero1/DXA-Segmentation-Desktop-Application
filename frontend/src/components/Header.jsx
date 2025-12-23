export default function Header() {
    return (
        <header
            className="w-full bg-neutral-900 border-b border-sky-400 shadow-sm px-4 pt-4 pb-2 relative flex justify-between items-start select-none"
            style={{ WebkitAppRegion: "drag" }}
        >
            <h1 className="text-4xl font-bold text-sky-700 drop-shadow-md pl-12 pt-4">
                Spine DXA Segmenter
            </h1>

            <div
                className="flex gap-2 absolute top-3 right-4"
                style={{ WebkitAppRegion: "no-drag" }}
            >
                <button
                    className="w-6 h-6 flex items-center justify-center text-white bg-neutral-700 hover:bg-neutral-600 rounded"
                    onClick={() => window.electronAPI.minimize()}
                    onMouseDown={(e) => e.preventDefault()}
                >
                    &#x2013;
                </button>
                <button
                    className="w-6 h-6 flex items-center justify-center text-white bg-neutral-700 hover:bg-neutral-600 rounded"
                    onClick={() => window.electronAPI.maximize()}
                    onMouseDown={(e) => e.preventDefault()}
                >
                    ☐
                </button>
                <button
                    className="w-6 h-6 flex items-center justify-center text-white bg-red-600 hover:bg-red-500 rounded"
                    onClick={() => window.electronAPI.close()}
                    onMouseDown={(e) => e.preventDefault()}
                >
                    ✕
                </button>
            </div>
        </header>
    );
}
