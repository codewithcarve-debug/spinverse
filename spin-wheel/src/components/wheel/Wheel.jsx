const COLORS = ["#8B5CF6", "#F472B6", "#F59E0B", "#10B981", "#3B82F6", "#EC4899", "#14B8A6", "#F97316", "#6366F1", "#A855F7", "#06B6D4", "#84CC16"];

function getSegmentPath(index, total, radius = 230) {
  const angle = (360 / total) * index - 90;
  const nextAngle = (360 / total) * (index + 1) - 90;
  const rad = (degree) => (degree * Math.PI) / 180;
  const x1 = 250 + radius * Math.cos(rad(angle));
  const y1 = 250 + radius * Math.sin(rad(angle));
  const x2 = 250 + radius * Math.cos(rad(nextAngle));
  const y2 = 250 + radius * Math.sin(rad(nextAngle));
  return `M 250 250 L ${x1} ${y1} A ${radius} ${radius} 0 0 1 ${x2} ${y2} Z`;
}

export default function Wheel({ options, rotation, spinning, onTransitionEnd }) {
  const total = options.length;
  const segmentAngle = 360 / total;
  return <div className="wheel-container">
    <div className="wheel-pointer"><div className="pointer-inner" /></div>
    <div className="wheel-outer">
      <svg viewBox="0 0 500 500" className="wheel-svg" style={{
        transform: `rotate(${rotation}deg)`,
        transition: spinning ? "transform 6s cubic-bezier(0.12, 0.72, 0.08, 1)" : "none",
      }} onTransitionEnd={onTransitionEnd}>
        <circle cx="250" cy="250" r="242" fill="#1a1428" stroke="#e9bd67" strokeWidth="5" />
        {options.map((option, index) => {
          const midAngle = (index + 0.5) * segmentAngle - 90;
          const x = 250 + 150 * Math.cos((midAngle * Math.PI) / 180);
          const y = 250 + 150 * Math.sin((midAngle * Math.PI) / 180);
          const textRotation = midAngle > 90 && midAngle < 270 ? midAngle + 180 : midAngle;
          return <g key={`${option}-${index}`}>
            <path d={getSegmentPath(index, total)} fill={COLORS[index % COLORS.length]} stroke="#ffffff" strokeOpacity="0.45" strokeWidth="2" />
            <circle cx={x} cy={y} r="3" fill="#fff" opacity="0.55" />
            <text x={x} y={y} fill="#fff" fontSize={total > 9 ? "13" : "17"} fontWeight="800"
              textAnchor="middle" dominantBaseline="middle" transform={`rotate(${textRotation} ${x} ${y})`}>
              {option.length > 14 ? option.slice(0, 12) + "…" : option}
            </text>
          </g>;
        })}
        <circle cx="250" cy="250" r="46" fill="#21182f" stroke="#e9bd67" strokeWidth="7" />
        <text x="250" y="250" fill="#ffc966" fontSize="18" fontWeight="900" textAnchor="middle" dominantBaseline="middle">SPIN</text>
      </svg>
    </div>
  </div>;
}
