import { Routes, Route } from "react-router-dom";
import MainPage from "./pages/MainPage";
import InfoPage from "./pages/InfoPage";

function App() {
    return (
        <Routes>
            <Route path="/" element={<MainPage />} />
            <Route path="/info" element={<InfoPage />} />
        </Routes>
    );
}

export default App;

