import { useEffect, useState } from "react";
import { Alert, Button, Card, Table } from "react-bootstrap";
import { Link, useParams } from "react-router-dom";
import api from "../api/client";

export default function AdminSubjectDetail() {
  const { id } = useParams();
  const [subject, setSubject] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get(`/subjects/${id}/`)
      .then((res) => setSubject(res.data))
      .catch((err) => setError(err.response?.data?.error || "Subject not found."));
  }, [id]);

  if (error) return <Alert variant="danger">{error}</Alert>;
  if (!subject) return <p>Loading…</p>;

  return (
    <div>
      <div className="mb-3">
        <Link to="/admin/subjects" className="small">← All subjects</Link>
      </div>
      <h1 className="page-title mb-1">{subject.name}</h1>
      <p className="text-muted">
        Code <strong>{subject.code}</strong>
        {subject.is_active ? "" : " · inactive"}
        {" · "}
        {subject.class_count ?? (subject.classes || []).length} class(es)
      </p>
      {subject.department ? (
        <p>
          Department:{" "}
          <Link to={`/admin/departments/${subject.department.id}`}>
            {subject.department.code} — {subject.department.name}
          </Link>
        </p>
      ) : null}
      {subject.description ? (
        <Card className="card-ars p-3 mb-3">
          <h5>About</h5>
          <p className="mb-0">{subject.description}</p>
        </Card>
      ) : null}

      <h5 className="mb-2">Classes with this subject</h5>
      <div className="card-ars p-0 overflow-auto">
        <Table hover responsive className="mb-0">
          <thead>
            <tr>
              <th>Class</th>
              <th>Teacher</th>
              <th>Students</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {(subject.classes || []).length === 0 ? (
              <tr>
                <td colSpan={4} className="text-muted">No classes linked yet.</td>
              </tr>
            ) : (
              (subject.classes || []).map((c) => (
                <tr key={c.id}>
                  <td>{c.name}</td>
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
