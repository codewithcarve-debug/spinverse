
export default function Header({
  activePage,
  sound,
  setSound,
  authUser,
  openAuth,
}) {
  const pageTitles = {
    wheel: "Project Discovery",
    ideas: "Explore Ideas",
    project_help: "Project Helper",
    selected: "Selected Idea",
  };

  return (
    <header className="workspace-header">
      <div>
        <div className="workspace-breadcrumb">
          SPINVERSE / WORKSPACE
        </div>

        <h1>{pageTitles[activePage] || "Project Discovery"}</h1>
      </div>

      <div className="workspace-header-actions">
        <button
          className="icon-button"
          onClick={() => setSound((prev) => !prev)}
          title={sound ? "Turn sound off" : "Turn sound on"}
          aria-label={sound ? "Turn sound off" : "Turn sound on"}
        >
          {sound ? "🔊" : "🔇"}
        </button>

        {!authUser && (
          <div className="auth-actions">
            <button
              className="auth-button auth-register-button"
              onClick={() => openAuth("register")}
            >
              Register
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
