import unicenLogo from '../assets/unicen_logo.png';

export default function Footer() {
    return (
        <footer className="w-full mt-24 bg-gradient-to-t from-neutral-900 to-neutral-800 shadow-inner pt-12 pb-4 px-8 relative">

            <div className="flex justify-center">
                <div className="bg-white pt-4 pb-4 px-4 rounded-xl backdrop-blur-md shadow-xl hover:shadow-2xl transition-all duration-300">
                    <img
                        src={unicenLogo}
                        alt="Logo UNICEN"
                        className="h-28 brightness-125 contrast-150 drop-shadow-2xl"
                    />
                </div>
            </div>

            <div className="absolute bottom-4 right-8 text-right text-white text-sm font-semibold leading-snug drop-shadow-sm opacity-90">
                <p>
                    Universidad Nacional del Centro de la Provincia de Buenos
                    Aires
                </p>
                <p className="pt-1">2025</p>
            </div>
        </footer>
    );
}
