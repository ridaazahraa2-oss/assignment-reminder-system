import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Card, Form, Modal } from "react-bootstrap";
import { Link } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { canStaffClasses } from "../auth/permissions";

const emptyForm = { name: "", join_code: "", department_id: "", subject_id: "" };

export default function ClassesPage() {
  const { user } = useAuth();
  const canManage = canStaffClasses(user);
  const [classes, setClasses] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [show, setShow] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const load = () => api.get("/classes/").then((res) => setClasses(res.data));

  useEffect(() => {
    load();
    if (canManage) {
      Promise.all([api.get("/departments/"), api.get("/subjects/")]).then(([dRes, sRes]) => {
        setDepartments(dRes.data);
        setSubjects(sRes.data);
        if (dRes.data.length) {
          const deptId = String(dRes.data[0].id);
          const forDept = sRes.data.filter((s) => String(s.department?.id || s.department_id) === deptId);
          setForm((f) => ({
            ...f,
            department_id: f.department_id || deptId,
            subject_id: f.subject_id || (forDept[0] ? String(forDept[0].id) : ""),
          }));
        }
      });
    }
  }, [canManage]);

  const subjectsForDept = useMemo(
    () =>
      subjects.filter(
        (s) => String(s.department?.id || s.department_id) === String(form.department_id)
      ),
    [subjects, form.department_id]
  );

  const onDeptChange = (department_id) => {
    const forDept = subjects.filter(
      (s) => String(s.department?.id || s.department_id) === String(department_id)
    );
    setForm({
      ...form,
      department_id,
      subject_id: forDept[0] ? String(forDept[0].id) : "",
    });
  };

  const createClass = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/classes/", {
        name: form.name,
        subject_id: Number(form.subject_id),
      });
      setShow(false);
      const deptId = departments[0] ? String(departments[0].id) : "";
      const forDept = subjects.filter(
        (s) => String(s.department?.id || s.department_id) === deptId
      );
      setForm({
        ...emptyForm,
        department_id: deptId,
        subject_id: forDept[0] ? String(forDept[0].id) : "",
      });
      load();
    } catch (err) {
      const data = err.response?.data;
      const first = data && typeof data === "object" ? Object.values(data)[0] : null;
      setError(
        (Array.isArray(first) ? first[0] : typeof first === "string" ? first : null) ||
          data?.error ||
          "Could not create class."
      );
    }
  };

  const joinClass = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const res = await api.post("/classes/join/", { join_code: form.join_code });
      setMessage(res.data.created ? "Joined class." : "You were already enrolled.");
      setForm({ ...form, join_code: "" });
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Invalid join code.");
    }
  };

  return (
    <div>
      <h1 className="page-title">{canManage ? "Your classes" : "My classes"}</h1>
      {error ? <Alert variant="danger">{error}</Alert> : null}
      {message ? <Alert variant="success">{message}</Alert> : null}

      {canManage ? (
        <Button className="mb-3" style={{ background: "#1b365d", border: 0 }} onClick={() => setShow(true)}>
          New class
        </Button>
      ) : (
        <Card className="card-ars p-3 mb-3">
          <Form className="d-flex gap-2" onSubmit={joinClass}>
            <Form.Control
              placeholder="Enter join code"
              value={form.join_code}
              onChange={(e) => setForm({ ...form, join_code: e.target.value.toUpperCase() })}
            />
            <Button type="submit" style={{ background: "#0f766e", border: 0 }}>Join</Button>
          </Form>
        </Card>
      )}

      <div className="row g-3">
        {classes.map((c) => (
          <div className="col-md-6" key={c.id}>
            <Card className="card-ars p-3 h-100">
              <h5>{c.name}</h5>
              <div className="text-muted mb-2">{c.subject?.name || "—"}</div>
              {c.department ? (
                <div className="small text-muted mb-1">
                  {c.department.code} — {c.department.name}
                </div>
              ) : null}
              {canManage ? (
                <div>
                  Join code: <span className="join-code">{c.join_code}</span>
                </div>
              ) : null}
              <div className="small text-muted mt-2">
                {c.student_count} students · {c.assignment_count} assignments
              </div>
              <Link to={`/classes/${c.id}`} className="mt-2 d-inline-block">Open</Link>
            </Card>
          </div>
        ))}
      </div>

      <Modal show={show} onHide={() => setShow(false)}>
        <Form onSubmit={createClass}>
          <Modal.Header closeButton><Modal.Title>Create class</Modal.Title></Modal.Header>
          <Modal.Body>
            <Form.Group className="mb-3">
              <Form.Label>Class name</Form.Label>
              <Form.Control required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Department</Form.Label>
              <Form.Select
                required
                value={form.department_id}
                onChange={(e) => onDeptChange(e.target.value)}
              >
                <option value="">Select department</option>
                {departments.map((d) => (
                  <option key={d.id} value={d.id}>{d.code} — {d.name}</option>
                ))}
              </Form.Select>
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Subject</Form.Label>
              <Form.Select
                required
                value={form.subject_id}
                onChange={(e) => setForm({ ...form, subject_id: e.target.value })}
                disabled={!form.department_id || subjectsForDept.length === 0}
              >
                <option value="">{subjectsForDept.length ? "Select subject" : "No subjects in this department"}</option>
                {subjectsForDept.map((s) => (
                  <option key={s.id} value={s.id}>{s.code} — {s.name}</option>
                ))}
              </Form.Select>
            </Form.Group>
          </Modal.Body>
          <Modal.Footer>
            <Button variant="secondary" onClick={() => setShow(false)}>Cancel</Button>
            <Button type="submit" style={{ background: "#1b365d", border: 0 }} disabled={!form.subject_id}>Create</Button>
          </Modal.Footer>
        </Form>
      </Modal>
    </div>
  );
}
