import { useState } from "react";
import SidebarPanel from "./SidebarPanel";
import Header from "./Header";
import Footer from "./Footer";
import PropTypes from "prop-types";

export default function Layout({children}) {
    const [isSidebarOpen, setIsSidebarOpen] = useState(false);

    return (
        <>
            <Header />

            <button
                onClick={() => setIsSidebarOpen((prev) => !prev)}
                className="fixed top-28 left-6 z-50 bg-sky-700 hover:bg-sky-600 text-white p-2 rounded-md shadow-md transition-colors"
                aria-label="Abrir/cerrar panel lateral"
                onMouseDown={(e) => e.preventDefault()}
            >
                <svg
                    xmlns="http://www.w3.org/2000/svg"
                    className="h-5 w-5"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                    strokeWidth={2}
                >
                    <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M4 6h16M4 12h16M4 18h16"
                    />
                </svg>
            </button>

            <div className="fixed inset-0 z-[-2] pointer-events-none">
                <div className="relative h-full w-full bg-neutral-900">
                    <div className="absolute inset-0 bg-gradient-to-r from-sky-400 via-sky-300 to-sky-400 opacity-20 blur-[100px] animate-gradient-xy"></div>
                </div>
            </div>

            <div className="w-screen min-h-screen flex flex-col justify-start items-center gap-6">
                {children}
            </div>

            <Footer />

            <SidebarPanel isOpen={isSidebarOpen} />
        </>
    );
}

Layout.propTypes = {
    children: PropTypes.node.isRequired,
};
