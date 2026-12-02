import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Card, Form } from "react-bootstrap";
import api from "../api/client";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import Countdown from "../components/Countdown";

export default function StudentDashboard() {
  const [rows, setRows] = useState([]);
  const [filters, setFilters] = useState({
    priority: "",
    status: "",
    subject: "",
  });

  const load = () => {
    const params = {};
    if (filters.priority) params.priority = filters.priority;
    if (filters.status) params.status = filters.status;
    if (filters.subject) params.subject = filters.subject;
    api.get("/assignments/student/", { params }).then((res) => setRows(res.data));
  };

  useEffect(() => {
    load();
  }, [filters.priority, filters.status, filters.subject]);

  const stats = useMemo(() => {
    const total = rows.length;
    return {
      total,
      high: rows.filter((r) => r.priority === "high").length,
      overdue: rows.filter((r) => r.status === "overdue").length,
      dueSoon: rows.filter((r) => r.hours_remaining <= 24 && r.status !== "completed").length,
    };
  }, [rows]);

  return (
    <div>
      <h1 className="page-title mb-1">Student dashboard</h1>
      <p className="text-muted">High-priority work stays at the top. Estimates help you plan. <Link to="/assignments">View all deadlines</Link></p>
      <div className="stat-grid mb-4">
        <div className="stat-card"><div className="label">Assignments</div><div className="value">{stats.total}</div></div>
        <div className="stat-card"><div className="label">High priority</div><div className="value">{stats.high}</div></div>
        <div className="stat-card"><div className="label">Due in 24h</div><div className="value">{stats.dueSoon}</div></div>
        <div className="stat-card"><div className="label">Overdue</div><div className="value text-danger">{stats.overdue}</div></div>
      </div>
      <Card className="card-ars p-3 mb-3">
        <div className="row g-2">
          <div className="col-md-3">
            <Form.Select value={filters.priority} onChange={(e) => setFilters({ ...filters, priority: e.target.value })}>
              <option value="">All priorities</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </Form.Select>
          </div>
          <div className="col-md-3">
            <Form.Select value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })}>
              <option value="">All statuses</option>
              <option value="assigned">Assigned</option>
              <option value="in_progress">In progress</option>
              <option value="completed">Completed</option>
              <option value="overdue">Overdue</option>
            </Form.Select>
          </div>
          <div className="col-md-4">
            <Form.Control
              placeholder="Filter by subject"
              value={filters.subject}
              onChange={(e) => setFilters({ ...filters, subject: e.target.value })}
            />
          </div>
        </div>
      </Card>
      <div className="d-flex flex-column gap-3">
        {rows.map((row) => (
          <Link key={row.id} to={`/assignments/${row.id}`} className="text-decoration-none text-dark">
            <Card className="card-ars p-3">
              <div className="d-flex justify-content-between flex-wrap gap-2">
                <div>
                  <h5 className="mb-1">{row.assignment.title}</h5>
                  <div className="text-muted small">
                    {row.assignment.subject} · {row.assignment.classroom_name}
                  </div>
                </div>
                <div className="text-end">
                  <Countdown deadline={row.assignment.deadline} />
                  <div className="small text-muted">
                    Est. {row.effective_hours}h
                  </div>
                </div>
              </div>
              <div className="mt-2 d-flex gap-2">
                <PriorityBadge value={row.priority} />
                <StatusBadge value={row.status} />
              </div>
            </Card>
          </Link>
        ))}
        {rows.length === 0 ? <p className="text-muted">No assignments yet. Join a class with a code.</p> : null}
      </div>
    </div>
  );
}
