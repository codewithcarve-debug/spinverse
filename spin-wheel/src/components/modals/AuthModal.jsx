export default function AuthModal({ mode, form, onChange, onSubmit, onClose, onSwitch, loading, error }) {
  return <div className="auth-overlay" onClick={onClose}><div className="auth-modal" onClick={(e) => e.stopPropagation()}>
    <button className="auth-close" onClick={onClose} disabled={loading}>×</button><div className="auth-modal-icon">✦</div>
    <h2>{mode === "login" ? "Welcome Back!" : "Join Spinverse"}</h2>
    <p>{mode === "login" ? "Login to continue your journey." : "Create your account and discover new ideas."}</p>
    <form onSubmit={onSubmit}>{mode === "register" && <>
      <input type="text" name="username" placeholder="Username" value={form.username} onChange={onChange} required />
      <input type="text" name="first_name" placeholder="First name" value={form.first_name} onChange={onChange} required />
      <input type="text" name="last_name" placeholder="Last name" value={form.last_name} onChange={onChange} required />
    </>}
      <input type="email" name="email" placeholder="Email address" value={form.email} onChange={onChange} autoComplete="email" required />
      <input type="password" name="password" placeholder="Password" value={form.password} onChange={onChange}
        autoComplete={mode === "login" ? "current-password" : "new-password"} minLength={mode === "register" ? 8 : undefined} required />
      {error && <div className="auth-error">{error}</div>}
      <button type="submit" className="auth-submit" disabled={loading}>{loading ? "PLEASE WAIT..." : mode === "login" ? "LOGIN" : "CREATE ACCOUNT"}</button>
    </form>
    <div className="auth-switch">{mode === "login" ? "Don't have an account?" : "Already have an account?"}
      <button type="button" onClick={onSwitch} disabled={loading}>{mode === "login" ? "Register" : "Login"}</button></div>
  </div></div>;
}
