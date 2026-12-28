export default function WinnerModal({ winner, close, spinAgain }) {
  return <div className="modal-overlay" onClick={close}><div className="winner-modal" onClick={(e) => e.stopPropagation()}>
    <div className="winner-icon">🏆</div><div className="winner-label">THE WHEEL HAS SPOKEN</div><h2>It's time for...</h2>
    <div className="winner-name">{winner}</div><p>Looks like destiny has made the choice for you!</p>
    <div className="winner-actions"><button className="primary-button" onClick={close}>LET'S DO IT!</button>
      <button className="secondary-button" onClick={spinAgain}>SPIN AGAIN ↻</button></div>
  </div></div>;
}
