import SpinItemManager from "../wheel/SpinItemManager";
import { Bot } from "lucide-react";

export default function Sidebar({ activePage, setActivePage, options, newSpinItem, setNewSpinItem, spinning, addSpinItem, removeSpinItem, authUser, selectedIdea, handleLogout, openAuth }) {
  return <aside className="workspace-nav">
    <a href="#" className="workspace-brand"><span className="workspace-brand-icon">✦</span><span>SPIN<span>VERSE</span></span></a>
    <div className="nav-section-label">WORKSPACE</div>
    <button className={`nav-item ${activePage === "wheel" ? "active" : ""}`} onClick={() => setActivePage("wheel")}><span className="nav-icon">◉</span><span>Spin Wheel</span></button>
    <button className={`nav-item ${activePage === "selected" ? "active" : ""}`} onClick={() => setActivePage("selected")}><span className="nav-icon">✧</span><span>Selected Idea</span>{selectedIdea && <span className="nav-indicator" />}</button>
    <button className={`nav-item ${activePage === "project_help" ? "active" : ""}`} onClick={() => setActivePage("project_help")}><span><Bot className="nav-icon" size={20} /></span> <span>Project Help</span>{selectedIdea && <span className="nav-indicator" />}</button>
    <button className={`nav-item ${activePage === "ideas" ? "active" : ""}`} onClick={() => setActivePage("ideas")}><span>💡</span> <span>Explore Ideas</span>{selectedIdea && <span className="nav-indicator" />}</button>
    {activePage === "wheel" && <SpinItemManager options={options} newSpinItem={newSpinItem} setNewSpinItem={setNewSpinItem}
      spinning={spinning} addSpinItem={addSpinItem} removeSpinItem={removeSpinItem} />}
    <div className="nav-bottom"><div className="nav-profile">
      <div className="nav-profile-avatar">{(`${authUser?.first_name?.charAt(0) || ""}${authUser?.last_name?.charAt(0) || ""}` || authUser?.username?.charAt(1) || "G").toUpperCase()}</div>
      <div className="nav-profile-info"><strong>{authUser?.username || authUser?.first_name || "Guest"}</strong><span>{authUser ? "Member" : "Not logged in"}</span></div>
    </div>
    {authUser ? <button className="nav-logout" onClick={handleLogout}>Logout</button> : <button className="nav-logout" onClick={() => openAuth("login")}>Login</button>}</div>
  </aside>;
}
