import { NavLink } from "react-router-dom";
import { Sparkles, Bot } from "lucide-react";

const Sidebar = () => {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Bot size={23} />
        </div>
        <span>Agent Studio</span>
      </div>

      <div className="sidebar-section">
        <p className="sidebar-label">AGENTS</p>

        <NavLink
          to="/idea-generate"
          className={({ isActive }) =>
            `sidebar-link ${isActive ? "active" : ""}`
          }
        >
          <Sparkles size={18} />
          <span>Idea Generate Agent</span>
        </NavLink>
      </div>
    </aside>
  );
};

export default Sidebar;