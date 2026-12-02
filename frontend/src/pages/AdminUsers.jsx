import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Form, Modal, Table } from "react-bootstrap";
import api from "../api/client";

const emptyCreate = { name: "", email: "", password: "", role: "student" };

function draftFrom(user) {
  return {
    role: user.role,
    is_active: user.is_active,
    perm_manage_users: user.perm_manage_users,
    perm_manage_all_classes: user.perm_manage_all_classes,
    perm_view_reports: user.perm_view_reports,
  };
}

export default function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [q, setQ] = useState("");
  const [role, setRole] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [show, setShow] = useState(false);
  const [form, setForm] = useState(emptyCreate);
  const [drafts, setDrafts] = useState({});
  const [saving, setSaving] = useState(null);

  const load = () => {
    api
      .get("/auth/users/")
      .then((res) => {
        setUsers(res.data);
        const next = {};
        res.data.forEach((u) => {
          next[u.id] = draftFrom(u);
        });
        setDrafts(next);
      })
      .catch((err) => setError(err.response?.data?.error || "Could not load users."));
  };

  useEffect(() => {
    load();
  }, []);

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    return users.filter((u) => {
      if (role && u.role !== role) return false;
      if (!query) return true;
      return (
        u.name.toLowerCase().includes(query) ||
        u.email.toLowerCase().includes(query)
      );
    });
  }, [users, q, role]);

  const stats = useMemo(
    () => ({
      total: users.length,
      students: users.filter((u) => u.role === "student").length,
      teachers: users.filter((u) => u.role === "teacher").length,
      admins: users.filter((u) => u.role === "admin").length,
    }),
    [users]
  );

  const createUser = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/auth/users/", form);
      setShow(false);
      setForm(emptyCreate);
      setMessage("User created.");
      load();
    } catch (err) {
      const data = err.response?.data;
      const first = data && typeof data === "object" ? Object.values(data)[0] : null;
      setError(
        (Array.isArray(first) ? first[0] : first) ||
          data?.error ||
          "Could not create user."
      );
    }
  };

  const saveRow = async (id) => {
    setError("");
    setSaving(id);
    try {
      await api.patch(`/auth/users/${id}/`, drafts[id]);
      setMessage("User updated.");
      load();
    } catch (err) {
      const data = err.response?.data;
      const first = data && typeof data === "object" ? Object.values(data)[0] : null;
      setError(
        (Array.isArray(first) ? first[0] : typeof first === "string" ? first : null) ||
          data?.error ||
          "Could not save user."
      );
    } finally {
      setSaving(null);
    }
  };

  const setDraft = (id, patch) => {
    setDrafts((prev) => ({ ...prev, [id]: { ...prev[id], ...patch } }));
  };

  return (
    <div>
      <h1 className="page-title">Users</h1>
      {error ? <Alert variant="danger">{error}</Alert> : null}
      {message ? <Alert variant="success">{message}</Alert> : null}

      <div className="stat-grid mb-4">
        <div className="stat-card"><div className="label">Total</div><div className="value">{stats.total}</div></div>
        <div className="stat-card"><div className="label">Students</div><div className="value">{stats.students}</div></div>
        <div className="stat-card"><div className="label">Teachers</div><div className="value">{stats.teachers}</div></div>
        <div className="stat-card"><div className="label">Admins</div><div className="value">{stats.admins}</div></div>
      </div>

      <div className="d-flex flex-wrap gap-2 mb-3">
        <Form.Control
          style={{ maxWidth: 280 }}
          placeholder="Search name or email"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <Form.Select
          style={{ maxWidth: 180 }}
          value={role}
          onChange={(e) => setRole(e.target.value)}
        >
          <option value="">All roles</option>
          <option value="student">Student</option>
          <option value="teacher">Teacher</option>
          <option value="admin">Admin</option>
        </Form.Select>
        <Button style={{ background: "#1b365d", border: 0 }} onClick={() => setShow(true)}>
          Create user
        </Button>
      </div>

      <div className="card-ars p-0 overflow-auto">
        <Table hover responsive className="mb-0">
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Active</th>
              <th>Manage users</th>
              <th>All classes</th>
              <th>Reports</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((u) => {
              const d = drafts[u.id] || draftFrom(u);
              return (
                <tr key={u.id}>
                  <td>{u.name}</td>
                  <td>{u.email}</td>
                  <td>
                    <Form.Select
                      size="sm"
                      value={d.role}
                      onChange={(e) => setDraft(u.id, { role: e.target.value })}
                    >
                      <option value="student">Student</option>
                      <option value="teacher">Teacher</option>
                      <option value="admin">Admin</option>
                    </Form.Select>
                  </td>
                  <td>
                    <Form.Check
                      checked={d.is_active}
                      onChange={(e) => setDraft(u.id, { is_active: e.target.checked })}
                    />
                  </td>
                  <td>
                    <Form.Check
                      checked={d.perm_manage_users}
                      onChange={(e) => setDraft(u.id, { perm_manage_users: e.target.checked })}
                    />
                  </td>
                  <td>
                    <Form.Check
                      checked={d.perm_manage_all_classes}
                      onChange={(e) => setDraft(u.id, { perm_manage_all_classes: e.target.checked })}
                    />
                  </td>
                  <td>
                    <Form.Check
                      checked={d.perm_view_reports}
                      onChange={(e) => setDraft(u.id, { perm_view_reports: e.target.checked })}
                    />
                  </td>
                  <td>
                    <Button
                      size="sm"
                      style={{ background: "#0f766e", border: 0 }}
                      disabled={saving === u.id}
                      onClick={() => saveRow(u.id)}
                    >
                      {saving === u.id ? "Saving…" : "Save"}
                    </Button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </Table>
      </div>

      <Modal show={show} onHide={() => setShow(false)}>
        <Form onSubmit={createUser}>
          <Modal.Header closeButton>
            <Modal.Title>Create user</Modal.Title>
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
            <Form.Group className="mb-3">
              <Form.Label>Email</Form.Label>
              <Form.Control
                required
                type="email"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Password</Form.Label>
              <Form.Control
                required
                type="password"
                minLength={8}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
              />
            </Form.Group>
            <Form.Group>
              <Form.Label>Role</Form.Label>
              <Form.Select
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
              >
                <option value="student">Student</option>
                <option value="teacher">Teacher</option>
                <option value="admin">Admin</option>
              </Form.Select>
            </Form.Group>
          </Modal.Body>
          <Modal.Footer>
            <Button variant="secondary" onClick={() => setShow(false)}>Cancel</Button>
            <Button type="submit" style={{ background: "#1b365d", border: 0 }}>Create</Button>
          </Modal.Footer>
        </Form>
      </Modal>
    </div>
  );
}
