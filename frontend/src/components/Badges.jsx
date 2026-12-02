export function PriorityBadge({ value }) {
  const map = { high: "danger", medium: "warning", low: "success" };
  return (
    <span className={`badge text-uppercase bg-${map[value] || "secondary"}`}>
      {value}
    </span>
  );
}

export function StatusBadge({ value }) {
  const map = {
    assigned: "secondary",
    in_progress: "info",
    submitted: "primary",
    completed: "success",
    overdue: "danger",
  };
  const label = (value || "").replace("_", " ");
  return (
    <span className={`badge text-capitalize bg-${map[value] || "secondary"}`}>
      {label}
    </span>
  );
}

export function SeverityBadge({ value }) {
  const map = { high: "danger", medium: "warning", low: "success", overdue: "dark" };
  const label = {
    high: "Red · 24h",
    medium: "Yellow · 3d",
    low: "Green · 7d",
    overdue: "Overdue",
  };
  return (
    <span className={`badge bg-${map[value] || "secondary"}`}>
      {label[value] || value}
    </span>
  );
}
