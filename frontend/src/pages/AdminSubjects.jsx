import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Form, Modal, Table } from "react-bootstrap";
import { Link } from "react-router-dom";
import api from "../api/client";

const emptyForm = { name: "", description: "", department_id: "", is_active: true };

export default function AdminSubjects() {
  const [rows, setRows] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [q, setQ] = useState("");
  const [deptFilter, setDeptFilter] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [show, setShow] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [busy, setBusy] = useState(false);

  const load = () =>
    api
      .get("/subjects/")
      .then((res) => setRows(res.data))
      .catch((err) => setError(err.response?.data?.error || "Could not load subjects."));

  useEffect(() => {
    load();
    api.get("/departments/").then((res) => setDepartments(res.data)).catch(() => {});
  }, []);

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    return rows.filter((s) => {
      if (deptFilter && String(s.department?.id || s.department_id) !== deptFilter) return false;
      if (!query) return true;
      return (
        s.name.toLowerCase().includes(query) ||
        String(s.code).toLowerCase().includes(query)
      );
    });
  }, [rows, q, deptFilter]);

  const openCreate = () => {
    setEditing(null);
    setForm({
      ...emptyForm,
      department_id: departments[0] ? String(departments[0].id) : "",
    });
    setShow(true);
  };

  const openEdit = (s) => {
    setEditing(s);
    setForm({
      name: s.name,
      description: s.description || "",
      department_id: String(s.department?.id || s.department_id || ""),
      is_active: s.is_active,
    });
    setShow(true);
  };

  const save = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const payload = {
        name: form.name,
        description: form.description,
        department_id: Number(form.department_id),
        is_active: form.is_active,
      };
      if (editing) {
        await api.patch(`/subjects/${editing.id}/`, payload);
        setMessage("Subject updated.");
      } else {
        await api.post("/subjects/", payload);
        setMessage("Subject created.");
      }
      setShow(false);
      load();
    } catch (err) {
      const data = err.response?.data;
      const first = data && typeof data === "object" ? Object.values(data)[0] : null;
      setError(
        (Array.isArray(first) ? first[0] : typeof first === "string" ? first : null) ||
          data?.error ||
          "Could not save subject."
      );
    } finally {
      setBusy(false);
    }
  };

  const remove = async (s) => {
    if (!window.confirm(`Delete subject ${s.name}?`)) return;
    setError("");
    try {
      await api.delete(`/subjects/${s.id}/`);
      setMessage("Subject deleted.");
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Could not delete subject.");
    }
  };

  return (
    <div>
      <h1 className="page-title">Subjects</h1>
      {error ? <Alert variant="danger">{error}</Alert> : null}
      {message ? <Alert variant="success">{message}</Alert> : null}

      <div className="d-flex flex-wrap gap-2 mb-3">
        <Form.Control
          style={{ maxWidth: 240 }}
          placeholder="Search name or code"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <Form.Select
          style={{ maxWidth: 220 }}
          value={deptFilter}
          onChange={(e) => setDeptFilter(e.target.value)}
        >
          <option value="">All departments</option>
          {departments.map((d) => (
            <option key={d.id} value={d.id}>{d.code} — {d.name}</option>
          ))}
        </Form.Select>
        <Button style={{ background: "#1b365d", border: 0 }} onClick={openCreate}>
          Create subject
        </Button>
      </div>

      <div className="card-ars p-0 overflow-auto">
        <Table hover responsive className="mb-0">
          <thead>
            <tr>
              <th>Code</th>
              <th>Name</th>
              <th>Department</th>
              <th>Classes</th>
              <th>Active</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((s) => (
              <tr key={s.id}>
                <td>
                  <Link to={`/admin/subjects/${s.id}`}>{s.code}</Link>
                </td>
                <td>{s.name}</td>
                <td>
                  {s.department ? (
                    <Link to={`/admin/departments/${s.department.id}`}>
                      {s.department.code} — {s.department.name}
                    </Link>
                  ) : "—"}
                </td>
                <td>{s.class_count ?? 0}</td>
                <td>{s.is_active ? "Yes" : "No"}</td>
                <td className="text-nowrap">
                  <Button size="sm" variant="outline-secondary" className="me-2" onClick={() => openEdit(s)}>
                    Edit
                  </Button>
                  <Button size="sm" variant="outline-danger" onClick={() => remove(s)}>
                    Delete
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      </div>

      <Modal show={show} onHide={() => setShow(false)}>
        <Form onSubmit={save}>
          <Modal.Header closeButton>
            <Modal.Title>{editing ? "Edit subject" : "Create subject"}</Modal.Title>
          </Modal.Header>
          <Modal.Body>
            <Form.Group className="mb-3">
              <Form.Label>Name</Form.Label>
              <Form.Control
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
              />
            </Form.Group>
            {editing ? (
              <Form.Group className="mb-3">
                <Form.Label>Code</Form.Label>
                <Form.Control value={editing.code} plaintext readOnly />
              </Form.Group>
            ) : null}
            <Form.Group className="mb-3">
              <Form.Label>Department</Form.Label>
              <Form.Select
                required
                value={form.department_id}
                onChange={(e) => setForm({ ...form, department_id: e.target.value })}
              >
                <option value="">Select department</option>
                {departments.map((d) => (
                  <option key={d.id} value={d.id}>{d.code} — {d.name}</option>
                ))}
              </Form.Select>
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Description</Form.Label>
              <Form.Control
                as="textarea"
                rows={3}
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </Form.Group>
            <Form.Check
              label="Active"
              checked={form.is_active}
              onChange={(e) => setForm({ ...form, is_active: e.target.checked })}
            />
          </Modal.Body>
          <Modal.Footer>
            <Button variant="secondary" onClick={() => setShow(false)}>Cancel</Button>
            <Button type="submit" style={{ background: "#1b365d", border: 0 }} disabled={busy}>
              {busy ? "Saving…" : "Save"}
            </Button>
          </Modal.Footer>
        </Form>
      </Modal>
    </div>
  );
}
