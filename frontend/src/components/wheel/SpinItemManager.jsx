export default function SpinItemManager({ options, newSpinItem, setNewSpinItem, spinning, addSpinItem, removeSpinItem }) {
  return <div className="spin-item-manager">
    <div className="nav-section-label spin-item-manager-heading"><span>SPIN ITEMS</span><span className="spin-item-count">{options.length}</span></div>
    <form className="spin-item-form" onSubmit={addSpinItem}>
      <input type="text" value={newSpinItem} onChange={(e) => setNewSpinItem(e.target.value)}
        placeholder="Add spin item..." maxLength={40} disabled={spinning} aria-label="New spin item" />
      <button type="submit" disabled={spinning || !newSpinItem.trim()} aria-label="Add spin item" title="Add spin item">+</button>
    </form>
    <div className="spin-item-list">{options.map((item) => <div className="spin-item-row" key={item}>
      <span title={item}>{item}</span>
      <button type="button" onClick={() => removeSpinItem(item)} disabled={spinning || options.length <= 2}
        title={options.length <= 2 ? "At least 2 items are required" : `Remove ${item}`} aria-label={`Remove ${item}`}>×</button>
    </div>)}</div>
    <p className="spin-item-hint">Minimum 2 items required</p>
  </div>;
}
