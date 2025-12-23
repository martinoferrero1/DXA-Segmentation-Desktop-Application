import Layout from "../components/Layout";

export default function InfoPage() {
    return (
        <Layout>
            <div className="bg-neutral-900 text-white p-8 rounded-2xl shadow-2xl max-w-3xl text-left leading-relaxed mt-24 space-y-8">
                <div>
                    <h2 className="text-2xl font-bold text-sky-400 mb-4">
                        ¿Qué hace esta aplicación?
                    </h2>
                    <p>
                        Esta aplicación permite la segmentación automática de
                        imágenes DXA de columna lumbar, centrándose en la
                        detección de las vértebras L1, L2, L3 y L4. Está
                        diseñada para mejorar la segmentación provista por los
                        equipos médicos, integrando herramientas de inteligencia
                        artificial.
                    </p>
                </div>

                <div>
                    <h2 className="text-xl font-semibold text-sky-300 mb-2">
                        ¿Cómo se utiliza?
                    </h2>
                    <ul className="list-disc list-inside space-y-2">
                        <li>
                            Subí una imagen DXA de columna lumbar (formato
                            TIFF).
                        </li>
                        <li>
                            Subí la imagen ROIS generada por el equipo (también
                            en formato TIFF).
                        </li>
                        <li>
                            Seleccioná un modelo UNet preentrenado, si deseás
                            incluir segmentación automática con IA.
                        </li>
                        <li>
                            Iniciá la segmentación y alterná entre los distintos
                            resultados generados.
                        </li>
                    </ul>
                </div>

                <div>
                    <h2 className="text-xl font-semibold text-sky-300 mb-2">
                        Tipos de segmentación disponibles
                    </h2>
                    <ul className="list-disc list-inside space-y-2">
                        <li>
                            <strong>Original:</strong> imagen DXA sin
                            modificaciones.
                        </li>
                        <li>
                            <strong>Classic:</strong> segmentación clásica
                            computacional.
                        </li>
                        <li>
                            <strong>ROIS:</strong> segmentación basada en la
                            imagen del equipo.
                        </li>
                        <li>
                            <strong>Model:</strong> salida del modelo UNet
                            seleccionado (si fue elegido).
                        </li>
                    </ul>
                </div>

                <div>
                    <h2 className="text-xl font-semibold text-sky-300 mb-2">
                        Modos de visualización
                    </h2>
                    <ul className="list-disc list-inside space-y-2">
                        <li>
                            <strong>Normal:</strong> escala de grises original.
                        </li>
                        <li>
                            <strong>Heatmap:</strong> intensidad por colores.
                        </li>
                        <li>
                            <strong>Binary:</strong> máscara segmentada (no
                            disponible para la imagen original).
                        </li>
                    </ul>
                </div>

                <div>
                    <h2 className="text-xl font-semibold text-sky-300 mb-2">
                        Otras funcionalidades
                    </h2>
                    <ul className="list-disc list-inside space-y-2">
                        <li>
                            Visualización de toda el área L1–L4 o de vértebras
                            individuales.
                        </li>
                        <li>Opción para mostrar grillas divisorias.</li>
                        <li>
                            Descarga individual o masiva de las imágenes
                            generadas.
                        </li>
                    </ul>
                </div>

                <div className="border-t border-sky-500 pt-6">
                    <h2 className="text-xl font-bold text-sky-400 mb-2">
                        Acerca del proyecto
                    </h2>
                    <p>
                        Esta aplicación fue desarrollada entre 2024 y 2025 en la
                        Universidad Nacional del Centro de la Provincia de
                        Buenos Aires como parte del proyecto final de la carrera
                        de Ingeniería en Sistemas de{" "}
                        <strong>Martino Ferrero</strong>, bajo la dirección de
                        los doctores <strong>José Massa</strong> y{" "}
                        <strong>Mailén González</strong>.
                    </p>
                </div>

                <div className="bg-neutral-800 p-4 rounded-xl shadow-inner text-center">
                    <h3 className="text-lg font-semibold text-sky-300 mb-1">
                        ¿Dudas o sugerencias?
                    </h3>
                    <p>
                        Podés contactar a través del correo:
                        <br />
                        <a
                            href="mailto:martinoferrero02@gmail.com"
                            className="text-sky-400 underline hover:text-sky-200"
                        >
                            martinoferrero02@gmail.com
                        </a>
                    </p>
                </div>
            </div>
        </Layout>
    );
}
