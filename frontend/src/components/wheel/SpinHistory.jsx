export default function SpinHistory({ history, showHistory, setShowHistory, clearHistory }) {
  return <div className="panel history-panel workspace-history">
    <div className="panel-heading"><div><h3>Spin History</h3><p>Your previous winners</p></div>
      <button className="collapse-button" onClick={() => setShowHistory((prev) => !prev)}>{showHistory ? "−" : "+"}</button>
    </div>
    {showHistory && <>
      <div className="history-list">{history.length ? history.slice(0, 8).map((item, index) =>
        <div className="history-item" key={`${item.date}-${index}`}>
          <div className="history-rank">{index === 0 ? "🏆" : `0${index + 1}`}</div>
          <div className="history-details"><strong>{item.name}</strong><span>{item.date}</span></div>
        </div>) : <div className="history-empty">Your spin history will appear here.</div>}
      </div>
      {history.length > 0 && <button className="clear-history" onClick={clearHistory}>Clear history</button>}
    </>}
  </div>;
}
