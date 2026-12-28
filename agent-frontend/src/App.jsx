import { BrowserRouter as Router, Navigate, Route, Routes } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import IdeaGenerateAgent from "./pages/IdeaGenerateAgent";
import './App.css'

const App = () => {
  return (
    <Router>
      <div className="app-layout">
        <Sidebar />

        <main className="main-content">
          <Routes>
            <Route
              path="/"
              element={<Navigate to="/idea-generate" replace />}
            />

            <Route
              path="/idea-generate"
              element={<IdeaGenerateAgent />}
            />
          </Routes>
        </main>
      </div>
    </Router>
  );
};

export default App;