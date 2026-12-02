import { useEffect, useState } from "react";
import { Alert, Button, Card } from "react-bootstrap";
import api from "../api/client";
import { SeverityBadge } from "../components/Badges";
import { useAuth } from "../context/AuthContext";

export default function Reminders() {
  const { user } = useAuth();
  const [data, setData] = useState({ results: [], unread_count: 0 });
  const [message, setMessage] = useState("");

  const load = () => api.get("/notifications/").then((res) => setData(res.data));
  useEffect(() => {
    load();
  }, []);

  const mark = async (id) => {
    await api.post(`/notifications/${id}/read/`);
    load();
  };

  const markAll = async () => {
    await api.post("/notifications/read-all/");
    load();
  };

  const runNow = async () => {
    const res = await api.post("/notifications/run/");
    setMessage(`Generated ${res.data.created} reminder(s).`);
    load();
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <div>
          <h1 className="page-title mb-0">Reminders & notifications</h1>
          <p className="text-muted mb-0">{data.unread_count} unread · red &lt; 24h, yellow &lt; 3d, green &lt; 7d</p>
        </div>
        <div className="d-flex gap-2">
          {user.role === "teacher" || user.role === "admin" ? (
            <Button variant="outline-secondary" onClick={runNow}>Run reminder job</Button>
          ) : null}
          <Button style={{ background: "#1b365d", border: 0 }} onClick={markAll}>Mark all read</Button>
        </div>
      </div>
      {message ? <Alert variant="success">{message}</Alert> : null}
      <div className="d-flex flex-column gap-3">
        {data.results.map((n) => (
          <Card key={n.id} className={`card-ars p-3 severity-${n.severity} ${n.is_read ? "opacity-75" : ""}`}>
            <div className="d-flex justify-content-between">
              <div>
                <h5 className="mb-1">{n.title}</h5>
                <p className="mb-2">{n.message}</p>
                <SeverityBadge value={n.severity} />
                <span className="small text-muted ms-2">{new Date(n.created_at).toLocaleString()}</span>
              </div>
              {!n.is_read ? (
                <Button size="sm" variant="outline-secondary" onClick={() => mark(n.id)}>Mark read</Button>
              ) : null}
            </div>
          </Card>
        ))}
        {data.results.length === 0 ? <p className="text-muted">No reminders yet. Deadlines inside 7 days generate colour-coded alerts.</p> : null}
      </div>
    </div>
  );
}
