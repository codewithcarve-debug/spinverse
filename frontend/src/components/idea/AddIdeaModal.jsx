export default function AddIdeaModal({ options, ideaForm, onChange, onSubmit, onClose, loading, error }) {
  return <div className="auth-overlay" onClick={onClose}><div className="auth-modal idea-modal" onClick={(e) => e.stopPropagation()}>
    <button className="auth-close" onClick={onClose} disabled={loading}>×</button><div className="auth-modal-icon">✦</div>
    <h2>Share Your Idea</h2><p>Have an interesting project in mind? Share it with the community.</p>
    <form onSubmit={onSubmit}><select name="category" value={ideaForm.category} onChange={onChange} required disabled={loading}>
      <option value="">Select Category</option>{options.map((option) => <option key={option} value={option}>{option}</option>)}</select>
      <input type="text" name="title" placeholder="Project title" value={ideaForm.title} onChange={onChange} maxLength={150} required disabled={loading} />
      <textarea name="description" placeholder="Describe your project idea..." value={ideaForm.description} onChange={onChange} maxLength={500} rows={4} required disabled={loading} />
      {error && <div className="auth-error">{error}</div>}
      <button type="submit" className="auth-submit" disabled={loading}>{loading ? "SUBMITTING..." : "SHARE IDEA ✦"}</button>
    </form></div></div>;
}
