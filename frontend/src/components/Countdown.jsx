import { useEffect, useState } from "react";
import { formatDistanceStrict } from "date-fns";

export default function Countdown({ deadline, showExact = false }) {
  const [now, setNow] = useState(new Date());

  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 30000);
    return () => clearInterval(id);
  }, []);

  const due = new Date(deadline);
  const late = due < now;
  const text = formatDistanceStrict(due, now, { roundingMethod: "floor" });

  return (
    <span className={late ? "text-danger fw-semibold" : "text-teal fw-semibold"}>
      {late ? `${text} overdue` : `${text} left`}
      {showExact ? (
        <span className="d-block small fw-normal text-muted">
          Due {due.toLocaleString()}
        </span>
      ) : null}
    </span>
  );
}
