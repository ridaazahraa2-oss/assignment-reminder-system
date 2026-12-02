import { useEffect, useState } from "react";
import { Alert, Button, Card, Table } from "react-bootstrap";
import { Link, useParams } from "react-router-dom";
import api from "../api/client";

export default function AdminDepartmentDetail() {
  const { id } = useParams();
  const [dept, setDept] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get(`/departments/${id}/`)
      .then((res) => setDept(res.data))
      .catch((err) => setError(err.response?.data?.error || "Department not found."));
  }, [id]);

  if (error) return <Alert variant="danger">{error}</Alert>;
  if (!dept) return <p>Loading…</p>;

  return (
    <div>
      <div className="mb-3">
        <Link to="/admin/departments" className="small">← All departments</Link>
      </div>
      <h1 className="page-title mb-1">{dept.name}</h1>
      <p className="text-muted">
        Code <strong>{dept.code}</strong>
        {dept.is_active ? "" : " · inactive"}
        {" · "}
        {dept.class_count ?? (dept.classes || []).length} class(es)
      </p>
      {dept.description ? (
        <Card className="card-ars p-3 mb-3">
          <h5>About</h5>
          <p className="mb-0">{dept.description}</p>
        </Card>
      ) : null}

      <h5 className="mb-2">Classes in this department</h5>
      <div className="card-ars p-0 overflow-auto">
        <Table hover responsive className="mb-0">
          <thead>
            <tr>
              <th>Class</th>
              <th>Subject</th>
              <th>Teacher</th>
              <th>Students</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {(dept.classes || []).length === 0 ? (
              <tr>
                <td colSpan={5} className="text-muted">No classes linked yet.</td>
              </tr>
            ) : (
              (dept.classes || []).map((c) => (
                <tr key={c.id}>
                  <td>{c.name}</td>
                  <td>{c.subject?.name || "—"}</td>
                  <td>{c.teacher?.name || "—"}</td>
                  <td>{c.student_count ?? 0}</td>
                  <td>
                    <Link to={`/classes/${c.id}`}>
                      <Button size="sm" style={{ background: "#0f766e", border: 0 }}>Open</Button>
                    </Link>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </div>
    </div>
  );
}
