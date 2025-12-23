import PropTypes from "prop-types";

export default function SelectingCard({ title, buttonText, onButtonClick, indication, children }) {

    return (
        <div className="w-full max-w-lg mx-auto bg-gray-100 rounded-2xl shadow-xl border border-gray-300 p-7 flex flex-col space-y-4">
            <h2 className="text-xl font-extrabold bg-gradient-to-r from-sky-800 via-cyan-700 to-sky-600 bg-clip-text text-transparent text-center tracking-wide drop-shadow-md">
                {title}
            </h2>
            <button
                onClick={onButtonClick}
                className="w-full cursor-pointer rounded-md bg-white py-3 px-5 text-left border border-gray-300 hover:border-gray-500 shadow-md hover:shadow-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-sky-500 text-base font-medium text-gray-700"
            >
                {buttonText}
            </button>
            <p className="text-sm italic text-gray-500 text-center">
                {indication}
            </p>
            {children}
        </div>
    );
}

SelectingCard.propTypes = {
    title: PropTypes.string,
    buttonText: PropTypes.string.isRequired,
    onButtonClick: PropTypes.func.isRequired,
    indication: PropTypes.string,
    children: PropTypes.node,
};
