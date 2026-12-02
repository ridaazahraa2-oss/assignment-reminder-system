import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Form, Modal, Table } from "react-bootstrap";
import { Link } from "react-router-dom";
import api from "../api/client";

const emptyForm = { name: "", description: "", is_active: true };

export default function AdminDepartments() {
  const [rows, setRows] = useState([]);
  const [q, setQ] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [show, setShow] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [busy, setBusy] = useState(false);

  const load = () =>
    api
      .get("/departments/")
      .then((res) => setRows(res.data))
      .catch((err) => setError(err.response?.data?.error || "Could not load departments."));

  useEffect(() => {
    load();
  }, []);

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    if (!query) return rows;
    return rows.filter(
      (d) =>
        d.name.toLowerCase().includes(query) ||
        d.code.toLowerCase().includes(query)
    );
  }, [rows, q]);

  const openCreate = () => {
    setEditing(null);
    setForm(emptyForm);
    setShow(true);
  };

  const openEdit = (d) => {
    setEditing(d);
    setForm({
      name: d.name,
      description: d.description || "",
      is_active: d.is_active,
    });
    setShow(true);
  };

  const save = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (editing) {
        await api.patch(`/departments/${editing.id}/`, form);
        setMessage("Department updated.");
      } else {
        await api.post("/departments/", form);
        setMessage("Department created.");
      }
      setShow(false);
      load();
    } catch (err) {
      const data = err.response?.data;
      const first = data && typeof data === "object" ? Object.values(data)[0] : null;
      setError(
        (Array.isArray(first) ? first[0] : typeof first === "string" ? first : null) ||
          data?.error ||
          "Could not save department."
      );
    } finally {
      setBusy(false);
    }
  };

  const remove = async (d) => {
    if (!window.confirm(`Delete department ${d.code}?`)) return;
    setError("");
    try {
      await api.delete(`/departments/${d.id}/`);
      setMessage("Department deleted.");
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Could not delete department.");
    }
  };

  return (
    <div>
      <h1 className="page-title">Departments</h1>
      {error ? <Alert variant="danger">{error}</Alert> : null}
      {message ? <Alert variant="success">{message}</Alert> : null}

      <div className="d-flex flex-wrap gap-2 mb-3">
        <Form.Control
          style={{ maxWidth: 280 }}
          placeholder="Search name or code"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <Button style={{ background: "#1b365d", border: 0 }} onClick={openCreate}>
          Create department
        </Button>
      </div>

      <div className="card-ars p-0 overflow-auto">
        <Table hover responsive className="mb-0">
          <thead>
            <tr>
              <th>Code</th>
              <th>Name</th>
              <th>Classes</th>
              <th>Active</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((d) => (
              <tr key={d.id}>
                <td>
                  <Link to={`/admin/departments/${d.id}`}>{d.code}</Link>
                </td>
                <td>{d.name}</td>
                <td>{d.class_count ?? 0}</td>
                <td>{d.is_active ? "Yes" : "No"}</td>
                <td className="text-nowrap">
                  <Button size="sm" variant="outline-secondary" className="me-2" onClick={() => openEdit(d)}>
                    Edit
                  </Button>
                  <Button size="sm" variant="outline-danger" onClick={() => remove(d)}>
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
            <Modal.Title>{editing ? "Edit department" : "Create department"}</Modal.Title>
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
