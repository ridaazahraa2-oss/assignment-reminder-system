import { useEffect, useState } from "react";
import { Alert, Button, Form } from "react-bootstrap";
import { useNavigate, useSearchParams } from "react-router-dom";
import api from "../api/client";

function toLocalInput(date) {
  const pad = (n) => String(n).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

export default function AssignmentForm({ editId }) {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [classes, setClasses] = useState([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    classroom: params.get("class") || "",
    title: "",
    description: "",
    deadline: toLocalInput(new Date(Date.now() + 20 * 3600 * 1000)),
    teacher_suggested_hours: "",
    max_score: 100,
    default_priority: "medium",
    default_status: "assigned",
    attachments: [],
  });

  useEffect(() => {
    api.get("/classes/").then((res) => setClasses(res.data));
    if (editId) {
      api.get(`/assignments/teacher/${editId}/`).then((res) => {
        const a = res.data;
        setForm((f) => ({
          ...f,
          classroom: a.classroom,
          title: a.title,
          description: a.description,
          deadline: toLocalInput(new Date(a.deadline)),
          teacher_suggested_hours: a.teacher_suggested_hours || "",
          max_score: a.max_score ?? 100,
        }));
      });
    }
  }, [editId]);

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const data = new FormData();
    data.append("classroom", form.classroom);
    data.append("title", form.title);
    data.append("description", form.description);
    data.append("deadline", new Date(form.deadline).toISOString());
    if (form.teacher_suggested_hours) {
      data.append("teacher_suggested_hours", form.teacher_suggested_hours);
    }
    data.append("max_score", String(form.max_score || 100));
    if (!editId) {
      data.append("default_priority", form.default_priority || "medium");
      data.append("default_status", form.default_status || "assigned");
    }
    [...form.attachments].forEach((file) => data.append("attachments", file));
    try {
      if (editId) {
        await api.patch(`/assignments/teacher/${editId}/`, data);
        navigate(`/assignments/teacher/${editId}`);
      } else {
        const res = await api.post("/assignments/teacher/", data);
        navigate(`/assignments/teacher/${res.data.id}`);
      }
    } catch (err) {
      setError(err.response?.data?.error || JSON.stringify(err.response?.data) || "Save failed.");
    }
  };

  return (
    <div style={{ maxWidth: 720 }}>
      <h1 className="page-title">{editId ? "Edit assignment" : "Create assignment"}</h1>
      {error ? <Alert variant="danger">{error}</Alert> : null}
      <Form className="card-ars p-4" onSubmit={onSubmit}>
        <Form.Group className="mb-3">
          <Form.Label>Class</Form.Label>
          <Form.Select required value={form.classroom} onChange={(e) => set("classroom", e.target.value)}>
            <option value="">Select class</option>
            {classes.map((c) => (
              <option key={c.id} value={c.id}>{c.name} — {c.subject?.name || "—"}</option>
            ))}
          </Form.Select>
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Title</Form.Label>
          <Form.Control required value={form.title} onChange={(e) => set("title", e.target.value)} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Description</Form.Label>
          <Form.Control as="textarea" rows={5} required value={form.description} onChange={(e) => set("description", e.target.value)} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Deadline</Form.Label>
          <Form.Control type="datetime-local" required value={form.deadline} onChange={(e) => set("deadline", e.target.value)} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Suggested hours (optional)</Form.Label>
          <Form.Control type="number" min="0.5" step="0.5" value={form.teacher_suggested_hours} onChange={(e) => set("teacher_suggested_hours", e.target.value)} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Max score</Form.Label>
          <Form.Control
            type="number"
            min="1"
            step="1"
            required
            value={form.max_score}
            onChange={(e) => set("max_score", Number(e.target.value))}
          />
        </Form.Group>
        {!editId ? (
          <div className="row g-3 mb-3">
            <div className="col-md-6">
              <Form.Label>Priority for students</Form.Label>
              <Form.Select
                value={form.default_priority}
                onChange={(e) => set("default_priority", e.target.value)}
              >
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </Form.Select>
              <div className="small text-muted">Applied to all enrolled students when published.</div>
            </div>
            <div className="col-md-6">
              <Form.Label>Status for students</Form.Label>
              <Form.Select
                value={form.default_status}
                onChange={(e) => set("default_status", e.target.value)}
              >
                <option value="assigned">Assigned</option>
                <option value="in_progress">In progress</option>
              </Form.Select>
            </div>
          </div>
        ) : null}
        <Form.Group className="mb-3">
          <Form.Label>Attachments (max 5, 10MB each)</Form.Label>
          <Form.Control type="file" multiple onChange={(e) => set("attachments", e.target.files)} />
        </Form.Group>
        <Button type="submit" style={{ background: "#1b365d", border: 0 }}>
          {editId ? "Save changes" : "Publish assignment"}
        </Button>
      </Form>
    </div>
  );
}
