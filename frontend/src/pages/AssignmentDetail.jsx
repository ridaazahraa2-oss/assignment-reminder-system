import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Alert, Button, Card, Form, Table } from "react-bootstrap";
import api from "../api/client";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import Countdown from "../components/Countdown";

export default function StudentAssignmentDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [row, setRow] = useState(null);
  const [error, setError] = useState("");
  const [hours, setHours] = useState("");

  const load = () =>
    api.get(`/assignments/student/${id}/`).then((res) => {
      setRow(res.data);
      setHours(res.data.student_adjusted_hours ?? res.data.estimated_hours);
    });

  useEffect(() => {
    load().catch((err) => {
      if (err.response?.status === 403) {
        navigate(`/assignments/teacher/${id}`);
      } else {
        setError(err.response?.data?.error || "Not found");
      }
    });
  }, [id]);

  const saveHours = async () => {
    const res = await api.patch(`/assignments/student/${id}/`, {
      student_adjusted_hours: Number(hours),
    });
    setRow(res.data);
  };

  if (error) return <Alert variant="danger">{error}</Alert>;
  if (!row) return <p>Loading…</p>;
  const a = row.assignment;
  const sub = row.latest_submission;

  return (
    <div>
      <h1 className="page-title">{a.title}</h1>
      <p className="text-muted">{a.subject} · {a.classroom_name}</p>
      <div className="d-flex gap-2 mb-3 align-items-center flex-wrap">
        <PriorityBadge value={row.priority} />
        <StatusBadge value={row.status} />
        <Countdown deadline={a.deadline} showExact />
        <span className="small text-muted">Priority and status are set by your teacher.</span>
      </div>
      <Card className="card-ars p-3 mb-3">
        <p style={{ whiteSpace: "pre-wrap" }}>{a.description}</p>
        <div className="small text-muted">Suggested completion time: {row.effective_hours} hours</div>
        <div className="small text-muted">Max score: {a.max_score ?? 100}</div>
        {(a.attachments || []).map((f) => (
          <div key={f.id}><a href={f.url} target="_blank" rel="noreferrer">{f.original_name}</a></div>
        ))}
      </Card>
      <Card className="card-ars p-3 mb-3">
        <h5>Your time estimate</h5>
        <Form.Label>Adjust estimate (hours)</Form.Label>
        <div className="d-flex gap-2" style={{ maxWidth: 280 }}>
          <Form.Control type="number" min="0.5" step="0.5" value={hours} onChange={(e) => setHours(e.target.value)} />
          <Button variant="outline-secondary" onClick={saveHours}>Save</Button>
        </div>
      </Card>
      <Card className="card-ars p-3 mb-3">
        <h5>Submit work</h5>
        {sub ? (
          <div>
            <div>Submitted {new Date(sub.submitted_at).toLocaleString()}</div>
            {(sub.files || []).map((f) => (
              <div key={f.id}>
                <a href={f.url} target="_blank" rel="noreferrer">
                  {(f.original_name || "").toLowerCase().endsWith(".pdf") ? "View PDF — " : ""}
                  {f.original_name}
                </a>
              </div>
            ))}
            {sub.grade != null ? (
              <Alert variant="success" className="mt-3 mb-0">
                <strong>Mark:</strong> {sub.grade} / {a.max_score ?? 100}
                {sub.feedback ? (
                  <div className="mt-2" style={{ whiteSpace: "pre-wrap" }}>
                    <strong>Feedback:</strong> {sub.feedback}
                  </div>
                ) : null}
              </Alert>
            ) : (
              <div className="small text-muted mt-2">Waiting for teacher to mark this submission.</div>
            )}
          </div>
        ) : new Date(a.deadline) < new Date() ? (
          <div className="text-muted">The deadline has passed. Late submissions are not accepted.</div>
        ) : (
          <Form onSubmit={async (e) => {
            e.preventDefault();
            const data = new FormData();
            [...e.target.files.files].forEach((f) => data.append("files", f));
            const res = await api.post(`/assignments/student/${id}/submit/`, data);
            setRow(res.data);
          }}>
            <Form.Control
              type="file"
              name="files"
              multiple
              required
              accept=".pdf,application/pdf"
              className="mb-2"
            />
            <Button type="submit" style={{ background: "#0f766e", border: 0 }}>Upload submission</Button>
            <div className="small text-muted mt-1">PDF only. Late submissions are not accepted.</div>
          </Form>
        )}
      </Card>
      <Link to="/assignments">Back to assignments</Link>
    </div>
  );
}

export function TeacherAssignmentDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [marks, setMarks] = useState({});
  const [feedback, setFeedback] = useState({});
  const [priorities, setPriorities] = useState({});
  const [statuses, setStatuses] = useState({});
  const [savingId, setSavingId] = useState(null);
  const [managingId, setManagingId] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const load = () =>
    api.get(`/assignments/teacher/${id}/`).then((res) => {
      setData(res.data);
      const nextMarks = {};
      const nextFeedback = {};
      const nextPriorities = {};
      const nextStatuses = {};
      (res.data.students || []).forEach((s) => {
        nextMarks[s.id] = s.latest_submission?.grade ?? "";
        nextFeedback[s.id] = s.latest_submission?.feedback ?? "";
        nextPriorities[s.id] = s.priority || "medium";
        nextStatuses[s.id] = s.status === "overdue" ? "overdue" : s.status || "assigned";
      });
      setMarks(nextMarks);
      setFeedback(nextFeedback);
      setPriorities(nextPriorities);
      setStatuses(nextStatuses);
    });

  useEffect(() => {
    load();
  }, [id]);

  const remove = async () => {
    if (!window.confirm("Permanently delete this assignment?")) return;
    await api.delete(`/assignments/teacher/${id}/`);
    navigate("/assignments");
  };

  const saveMark = async (studentRowId) => {
    setError("");
    setMessage("");
    setSavingId(studentRowId);
    try {
      await api.post(`/assignments/student/${studentRowId}/grade/`, {
        grade: Number(marks[studentRowId]),
        feedback: feedback[studentRowId] || "",
      });
      await load();
      setMessage("Mark saved.");
    } catch (err) {
      setError(err.response?.data?.error || "Could not save mark.");
    } finally {
      setSavingId(null);
    }
  };

  const savePriorityStatus = async (studentRowId) => {
    setError("");
    setMessage("");
    setManagingId(studentRowId);
    try {
      const payload = { priority: priorities[studentRowId] };
      const st = statuses[studentRowId];
      if (st && st !== "overdue") {
        payload.status = st;
      }
      await api.patch(`/assignments/student/${studentRowId}/manage/`, payload);
      await load();
      setMessage("Priority / status updated.");
    } catch (err) {
      setError(err.response?.data?.error || err.response?.data?.status?.[0] || "Could not update priority/status.");
    } finally {
      setManagingId(null);
    }
  };

  if (!data) return <p>Loading…</p>;
  const maxScore = data.max_score ?? 100;

  return (
    <div>
      <div className="d-flex justify-content-between">
        <h1 className="page-title">{data.title}</h1>
        <div className="d-flex gap-2">
          <Button variant="outline-secondary" onClick={() => navigate(`/assignments/${id}/edit`)}>Edit</Button>
          <Button variant="outline-danger" onClick={remove}>Delete</Button>
        </div>
      </div>
      <p className="text-muted">{data.classroom_name}</p>
      <div className="mb-3">
        <Countdown deadline={data.deadline} showExact />
      </div>
      <Card className="card-ars p-3 mb-3">
        <p style={{ whiteSpace: "pre-wrap" }}>{data.description}</p>
        <div>
          Estimated {data.estimated_hours}h · Out of {maxScore} · {data.completed_count}/{data.student_count} completed
        </div>
      </Card>
      {message ? <Alert variant="success">{message}</Alert> : null}
      {error ? <Alert variant="danger">{error}</Alert> : null}
      <Card className="card-ars p-3">
        <h5>Student progress & marking</h5>
        <p className="small text-muted">
          Set each student’s priority and status, review submitted files, then enter a mark (0–{maxScore}).
        </p>
        <Table responsive hover>
          <thead>
            <tr>
              <th>Student</th>
              <th>Priority</th>
              <th>Status</th>
              <th>Update</th>
              <th>Hours</th>
              <th>Submission</th>
              <th>Mark</th>
              <th>Feedback</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {(data.students || []).map((s) => {
              const hasSub = Boolean(s.latest_submission);
              const isOverdue = s.status === "overdue";
              return (
                <tr key={s.id}>
                  <td>{s.name}<div className="small text-muted">{s.email}</div></td>
                  <td style={{ minWidth: 110 }}>
                    <Form.Select
                      size="sm"
                      value={priorities[s.id] || "medium"}
                      onChange={(e) => setPriorities((p) => ({ ...p, [s.id]: e.target.value }))}
                    >
                      <option value="high">High</option>
                      <option value="medium">Medium</option>
                      <option value="low">Low</option>
                    </Form.Select>
                  </td>
                  <td style={{ minWidth: 130 }}>
                    {isOverdue ? (
                      <StatusBadge value="overdue" />
                    ) : (
                      <Form.Select
                        size="sm"
                        value={statuses[s.id] || "assigned"}
                        onChange={(e) => setStatuses((st) => ({ ...st, [s.id]: e.target.value }))}
                      >
                        <option value="assigned">Assigned</option>
                        <option value="in_progress">In progress</option>
                        <option value="submitted">Submitted</option>
                        <option value="completed">Completed</option>
                      </Form.Select>
                    )}
                  </td>
                  <td>
                    <Button
                      size="sm"
                      variant="outline-secondary"
                      disabled={managingId === s.id}
                      onClick={() => savePriorityStatus(s.id)}
                    >
                      {managingId === s.id ? "…" : "Update"}
                    </Button>
                  </td>
                  <td>{s.effective_hours}</td>
                  <td>
                    {hasSub ? (
                      <div>
                        <div className="small">{new Date(s.latest_submission.submitted_at).toLocaleString()}</div>
                        {(s.latest_submission.files || []).map((f) => {
                          const isPdf = (f.original_name || "").toLowerCase().endsWith(".pdf")
                            || (f.url || "").toLowerCase().includes(".pdf");
                          return (
                            <div key={f.id} className="mb-1">
                              <div className="small">{f.original_name}</div>
                              {isPdf ? (
                                <a href={f.url} target="_blank" rel="noreferrer">View PDF</a>
                              ) : (
                                <a href={f.url} target="_blank" rel="noreferrer">Open file</a>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    ) : "—"}
                  </td>
                  <td style={{ minWidth: 90 }}>
                    {hasSub ? (
                      <Form.Control
                        type="number"
                        min={0}
                        max={maxScore}
                        step="0.5"
                        value={marks[s.id] ?? ""}
                        onChange={(e) => setMarks((m) => ({ ...m, [s.id]: e.target.value }))}
                      />
                    ) : "—"}
                  </td>
                  <td style={{ minWidth: 160 }}>
                    {hasSub ? (
                      <Form.Control
                        as="textarea"
                        rows={2}
                        value={feedback[s.id] ?? ""}
                        onChange={(e) => setFeedback((f) => ({ ...f, [s.id]: e.target.value }))}
                        placeholder="Optional feedback"
                      />
                    ) : "—"}
                  </td>
                  <td>
                    {hasSub ? (
                      <Button
                        size="sm"
                        style={{ background: "#1b365d", border: 0 }}
                        disabled={savingId === s.id || marks[s.id] === "" || marks[s.id] == null}
                        onClick={() => saveMark(s.id)}
                      >
                        {savingId === s.id ? "Saving…" : "Save mark"}
                      </Button>
                    ) : "—"}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </Table>
      </Card>
      <Link to="/assignments">Back to assignments</Link>
    </div>
  );
}
