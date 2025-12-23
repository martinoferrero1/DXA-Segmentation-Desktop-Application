import { Link } from "react-router-dom";
import PropTypes from "prop-types";

const SidebarPanel = ({ isOpen }) => {
    if (!isOpen) return null;

    return (
        <div
            id="sidebar-panel"
            className="fixed top-40 left-6 h-[calc(60vh-6rem)] w-40 bg-neutral-900 z-40 border border-sky-500 rounded-xl shadow-2xl p-6
                       transition-all duration-500 ease-in-out animate-fade-in-up"
        >
            <div className="flex flex-col gap-4">
                <Link
                    to="/"
                    className="text-sky-400 font-semibold text-lg hover:text-sky-200 transition"
                >
                    Principal
                </Link>
                <Link
                    to="/info"
                    className="text-sky-400 font-semibold text-lg hover:text-sky-200 transition"
                >
                    Más info
                </Link>
            </div>
        </div>
    );
};

SidebarPanel.propTypes = {
    isOpen: PropTypes.bool.isRequired,
};

export default SidebarPanel;
