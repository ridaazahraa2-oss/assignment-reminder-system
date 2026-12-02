import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Button, Card } from "react-bootstrap";
import api from "../api/client";

export default function TeacherDashboard() {
  const [assignments, setAssignments] = useState([]);
  const [classes, setClasses] = useState([]);

  useEffect(() => {
    api.get("/assignments/teacher/").then((res) => setAssignments(res.data));
    api.get("/classes/").then((res) => setClasses(res.data));
  }, []);

  const stats = useMemo(() => {
    const students = assignments.reduce((s, a) => s + (a.student_count || 0), 0);
    const completed = assignments.reduce((s, a) => s + (a.completed_count || 0), 0);
    const overdue = assignments.reduce((s, a) => s + (a.overdue_count || 0), 0);
    return {
      classes: classes.length,
      assignments: assignments.length,
      students,
      completed,
      overdue,
    };
  }, [assignments, classes]);

  return (
    <div>
      <div className="d-flex justify-content-between align-items-start mb-3">
        <div>
          <h1 className="page-title mb-1">Teacher dashboard</h1>
          <p className="text-muted mb-0">Class workload, submissions, and upcoming deadlines. <Link to="/assignments">View all deadlines</Link></p>
        </div>
        <Link to="/assignments/new">
          <Button style={{ background: "#0f766e", border: 0 }}>Create assignment</Button>
        </Link>
      </div>
      <div className="stat-grid mb-4">
        <div className="stat-card"><div className="label">Classes</div><div className="value">{stats.classes}</div></div>
        <div className="stat-card"><div className="label">Assignments</div><div className="value">{stats.assignments}</div></div>
        <div className="stat-card"><div className="label">Completed rows</div><div className="value">{stats.completed}</div></div>
        <div className="stat-card"><div className="label">Overdue rows</div><div className="value text-danger">{stats.overdue}</div></div>
      </div>
      <h5 className="mb-3">Recent assignments</h5>
      <div className="d-flex flex-column gap-3">
        {assignments.map((a) => (
          <Link key={a.id} to={`/assignments/teacher/${a.id}`} className="text-decoration-none text-dark">
            <Card className="card-ars p-3">
              <div className="d-flex justify-content-between">
                <div>
                  <h5 className="mb-1">{a.title}</h5>
                  <div className="small text-muted">{a.classroom_name} · {a.subject}</div>
                </div>
                <div className="small text-end">
                  <div>Due {new Date(a.deadline).toLocaleString()}</div>
                  <div>{a.completed_count}/{a.student_count} completed · {a.overdue_count} overdue</div>
                </div>
              </div>
            </Card>
          </Link>
        ))}
        {assignments.length === 0 ? <p className="text-muted">Create a class, then publish an assignment.</p> : null}
      </div>
    </div>
  );
}
