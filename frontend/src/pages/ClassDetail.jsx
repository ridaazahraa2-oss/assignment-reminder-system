import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Alert, Button, Card, Form, Nav, Table } from "react-bootstrap";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";
import { StatusBadge } from "../components/Badges";
import { canManageUsers, canStaffClasses, isStudent } from "../auth/permissions";

const TABS = ["overview", "materials", "assignments", "quizzes", "forum", "announcements", "grades"];

export default function ClassDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const canManage = canStaffClasses(user);
  const studentView = isStudent(user);
  const canLinkDept = canManageUsers(user);
  const [tab, setTab] = useState("overview");
  const [classroom, setClassroom] = useState(null);
  const [error, setError] = useState("");
  const [materials, setMaterials] = useState([]);
  const [assignments, setAssignments] = useState([]);
  const [quizzes, setQuizzes] = useState([]);
  const [announcements, setAnnouncements] = useState([]);
  const [topics, setTopics] = useState([]);
  const [grades, setGrades] = useState(null);
  const [enrollEmail, setEnrollEmail] = useState("");
  const [sectionTitle, setSectionTitle] = useState("Week 1");
  const [material, setMaterial] = useState({ title: "", kind: "file", url: "", section: "", file: null });
  const [announce, setAnnounce] = useState({ title: "", body: "" });
  const [topic, setTopic] = useState({ title: "", body: "" });

  const loadClass = () =>
    api.get(`/classes/${id}/`).then((res) => setClassroom(res.data));

  useEffect(() => {
    loadClass().catch((err) => setError(err.response?.data?.error || "Not found"));
  }, [id]);

  useEffect(() => {
    if (tab === "materials") api.get("/content/", { params: { classroom: id } }).then((r) => setMaterials(r.data));
    if (tab === "assignments") {
      const path = studentView ? "/assignments/student/" : "/assignments/teacher/";
      api.get(path, { params: { classroom: id } }).then((r) => setAssignments(r.data));
    }
    if (tab === "quizzes") api.get("/quizzes/", { params: { classroom: id } }).then((r) => setQuizzes(r.data));
    if (tab === "announcements") api.get("/communication/announcements/", { params: { classroom: id } }).then((r) => setAnnouncements(r.data));
    if (tab === "forum") api.get("/communication/forum/topics/", { params: { classroom: id } }).then((r) => setTopics(r.data));
    if (tab === "grades") api.get("/gradebook/", { params: { classroom: id } }).then((r) => setGrades(r.data));
  }, [tab, id, studentView]);

  const groupedMaterials = useMemo(() => {
    const groups = {};
    materials.forEach((m) => {
      const key = m.section_title || "General";
      groups[key] = groups[key] || [];
      groups[key].push(m);
    });
    return groups;
  }, [materials]);

  if (error) return <Alert variant="danger">{error}</Alert>;
  if (!classroom) return <p>Loading…</p>;

  const enroll = async (e) => {
    e.preventDefault();
    await api.post(`/classes/${id}/enroll/`, { email: enrollEmail });
    setEnrollEmail("");
    loadClass();
  };

  const addSection = async (e) => {
    e.preventDefault();
    await api.post(`/classes/${id}/sections/`, { title: sectionTitle, week_or_topic: sectionTitle, order: (classroom.sections || []).length + 1 });
    loadClass();
  };

  const addMaterial = async (e) => {
    e.preventDefault();
    const data = new FormData();
    data.append("classroom", id);
    data.append("title", material.title);
    data.append("kind", material.kind);
    if (material.section) data.append("section", material.section);
    if (material.url) data.append("url", material.url);
    if (material.file) data.append("file", material.file);
    await api.post("/content/", data);
    setMaterial({ title: "", kind: "file", url: "", section: "", file: null });
    api.get("/content/", { params: { classroom: id } }).then((r) => setMaterials(r.data));
  };

  const postAnnounce = async (e) => {
    e.preventDefault();
    await api.post("/communication/announcements/", { classroom: Number(id), ...announce });
    setAnnounce({ title: "", body: "" });
    api.get("/communication/announcements/", { params: { classroom: id } }).then((r) => setAnnouncements(r.data));
  };

  const postTopic = async (e) => {
    e.preventDefault();
    await api.post("/communication/forum/topics/", { classroom: Number(id), ...topic });
    setTopic({ title: "", body: "" });
    api.get("/communication/forum/topics/", { params: { classroom: id } }).then((r) => setTopics(r.data));
  };

  return (
    <div>
      <h1 className="page-title">{classroom.name}</h1>
      <p className="text-muted">
        {classroom.subject ? (
          canLinkDept ? (
            <Link to={`/admin/subjects/${classroom.subject.id}`}>
              {classroom.subject.code} — {classroom.subject.name}
            </Link>
          ) : (
            <span>{classroom.subject.code} — {classroom.subject.name}</span>
          )
        ) : (
          "No subject"
        )}
        {" · "}
        {classroom.department ? (
          canLinkDept ? (
            <Link to={`/admin/departments/${classroom.department.id}`}>
              {classroom.department.code} — {classroom.department.name}
            </Link>
          ) : (
            <span>{classroom.department.code} — {classroom.department.name}</span>
          )
        ) : (
          "No department"
        )}
        {" · "}
        {classroom.category}
        {classroom.start_date ? ` · ${classroom.start_date} → ${classroom.end_date || "open"}` : ""}
      </p>
      {canManage ? (
        <div className="mb-2">
          Join code: <span className="join-code">{classroom.join_code}</span>
        </div>
      ) : (
        <Button variant="outline-danger" className="mb-2" onClick={async () => { await api.post(`/classes/${id}/leave/`); window.location.href = "/classes"; }}>
          Leave class
        </Button>
      )}
      <Nav variant="tabs" activeKey={tab} onSelect={setTab} className="mb-3">
        {TABS.map((t) => (
          <Nav.Item key={t}><Nav.Link eventKey={t} className="text-capitalize">{t}</Nav.Link></Nav.Item>
        ))}
      </Nav>

      {tab === "overview" ? (
        <div>
          <Card className="card-ars p-3 mb-3">
            <h5>Schedule & weights</h5>
            <div>Assignments {classroom.assignment_weight}% · Quizzes {classroom.quiz_weight}%</div>
            <h6 className="mt-3">Weekly / topic structure</h6>
            <ul>
              {(classroom.sections || []).map((s) => <li key={s.id}>{s.title} {s.week_or_topic ? `(${s.week_or_topic})` : ""}</li>)}
            </ul>
            {canManage ? (
              <Form className="d-flex gap-2" onSubmit={addSection}>
                <Form.Control value={sectionTitle} onChange={(e) => setSectionTitle(e.target.value)} />
                <Button type="submit" size="sm" style={{ background: "#1b365d", border: 0 }}>Add section</Button>
              </Form>
            ) : null}
          </Card>
          {canManage ? (
            <Form className="card-ars p-3 mb-3 d-flex gap-2" onSubmit={enroll}>
              <Form.Control type="email" placeholder="Enroll student by email" value={enrollEmail} onChange={(e) => setEnrollEmail(e.target.value)} />
              <Button type="submit" style={{ background: "#0f766e", border: 0 }}>Enroll</Button>
            </Form>
          ) : null}
          <Card className="card-ars p-3">
            <h5>Enrolled students</h5>
            <Table responsive hover>
              <thead><tr><th>Name</th><th>Email</th></tr></thead>
              <tbody>
                {(classroom.students || []).map((s) => (
                  <tr key={s.id}><td>{s.student.name}</td><td>{s.student.email}</td></tr>
                ))}
              </tbody>
            </Table>
          </Card>
        </div>
      ) : null}

      {tab === "materials" ? (
        <div>
          {canManage ? (
            <Form className="card-ars p-3 mb-3" onSubmit={addMaterial}>
              <div className="row g-2">
                <div className="col-md-4"><Form.Control required placeholder="Title" value={material.title} onChange={(e) => setMaterial({ ...material, title: e.target.value })} /></div>
                <div className="col-md-2">
                  <Form.Select value={material.kind} onChange={(e) => setMaterial({ ...material, kind: e.target.value })}>
                    <option value="file">File</option>
                    <option value="link">Link</option>
                  </Form.Select>
                </div>
                <div className="col-md-3">
                  <Form.Select value={material.section} onChange={(e) => setMaterial({ ...material, section: e.target.value })}>
                    <option value="">No section</option>
                    {(classroom.sections || []).map((s) => <option key={s.id} value={s.id}>{s.title}</option>)}
                  </Form.Select>
                </div>
                <div className="col-md-3">
                  {material.kind === "link" ? (
                    <Form.Control placeholder="https://…" value={material.url} onChange={(e) => setMaterial({ ...material, url: e.target.value })} />
                  ) : (
                    <Form.Control type="file" onChange={(e) => setMaterial({ ...material, file: e.target.files[0] })} />
                  )}
                </div>
              </div>
              <Button className="mt-2" type="submit" size="sm" style={{ background: "#1b365d", border: 0 }}>Upload</Button>
            </Form>
          ) : null}
          {Object.entries(groupedMaterials).map(([group, items]) => (
            <Card key={group} className="card-ars p-3 mb-3">
              <h5>{group}</h5>
              {items.map((m) => (
                <div key={m.id} className="d-flex justify-content-between">
                  <div>
                    {m.kind === "link" ? <a href={m.url} target="_blank" rel="noreferrer">{m.title}</a> : <a href={m.file_url}>{m.title}</a>}
                    <span className="small text-muted ms-2">{m.download_count} downloads</span>
                  </div>
                </div>
              ))}
            </Card>
          ))}
        </div>
      ) : null}

      {tab === "assignments" ? (
        <div>
          {canManage ? <Link className="btn mb-3" style={{ background: "#0f766e", color: "#fff" }} to={`/assignments/new?class=${id}`}>New assignment</Link> : null}
          {assignments.map((a) => {
            const title = a.title || a.assignment?.title;
            const href = studentView ? `/assignments/${a.id}` : `/assignments/teacher/${a.id || a.assignment?.id}`;
            return (
              <Card key={a.id} className="card-ars p-3 mb-2">
                <Link to={href}>{title}</Link>
                {a.status ? <StatusBadge value={a.status} /> : null}
              </Card>
            );
          })}
        </div>
      ) : null}

      {tab === "quizzes" ? (
        <div>
          {canManage ? <Link className="btn mb-3" style={{ background: "#0f766e", color: "#fff" }} to={`/quizzes/new?class=${id}`}>New quiz</Link> : null}
          {quizzes.map((q) => (
            <Card key={q.id} className="card-ars p-3 mb-2 d-flex flex-row justify-content-between">
              <div>
                <div className="fw-semibold">{q.title}</div>
                <div className="small text-muted">{q.time_limit_minutes} min · {q.max_score} pts</div>
              </div>
              {studentView ? (
                <Link to={`/quizzes/${q.id}/take`}>Take quiz</Link>
              ) : (
                <Link to={`/quizzes/${q.id}/results`}>Results</Link>
              )}
            </Card>
          ))}
        </div>
      ) : null}

      {tab === "announcements" ? (
        <div>
          {canManage ? (
            <Form className="card-ars p-3 mb-3" onSubmit={postAnnounce}>
              <Form.Control className="mb-2" placeholder="Title" value={announce.title} onChange={(e) => setAnnounce({ ...announce, title: e.target.value })} />
              <Form.Control as="textarea" rows={3} className="mb-2" placeholder="Body" value={announce.body} onChange={(e) => setAnnounce({ ...announce, body: e.target.value })} />
              <Button type="submit" style={{ background: "#1b365d", border: 0 }}>Post announcement</Button>
            </Form>
          ) : null}
          {announcements.map((a) => (
            <Card key={a.id} className="card-ars p-3 mb-2">
              <h5>{a.title}</h5>
              <div className="small text-muted">{a.author_name} · {new Date(a.created_at).toLocaleString()}</div>
              <p className="mb-0">{a.body}</p>
            </Card>
          ))}
        </div>
      ) : null}

      {tab === "forum" ? (
        <div>
          <Form className="card-ars p-3 mb-3" onSubmit={postTopic}>
            <Form.Control className="mb-2" placeholder="Topic title" value={topic.title} onChange={(e) => setTopic({ ...topic, title: e.target.value })} />
            <Form.Control as="textarea" rows={2} className="mb-2" placeholder="First post" value={topic.body} onChange={(e) => setTopic({ ...topic, body: e.target.value })} />
            <Button type="submit" style={{ background: "#0f766e", border: 0 }}>Start topic</Button>
          </Form>
          {topics.map((t) => (
            <Card key={t.id} className="card-ars p-3 mb-2">
              <Link to={`/forum/${t.id}`}>{t.title}</Link>
              <div className="small text-muted">{t.author_name} · {t.post_count} posts</div>
            </Card>
          ))}
        </div>
      ) : null}

      {tab === "grades" && grades ? (
        <div>
          {canManage ? (
            <div className="mb-3 d-flex gap-2">
              <a className="btn btn-outline-secondary" href="#" onClick={async (e) => {
                e.preventDefault();
                const res = await api.get("/gradebook/", { params: { classroom: id, format: "csv" }, responseType: "blob" });
                const url = window.URL.createObjectURL(res.data);
                const a = document.createElement("a"); a.href = url; a.download = "gradebook.csv"; a.click();
              }}>CSV</a>
              <a className="btn btn-outline-secondary" href="#" onClick={async (e) => {
                e.preventDefault();
                const res = await api.get("/gradebook/", { params: { classroom: id, format: "pdf" }, responseType: "blob" });
                const url = window.URL.createObjectURL(res.data);
                const a = document.createElement("a"); a.href = url; a.download = "gradebook.pdf"; a.click();
              }}>PDF</a>
            </div>
          ) : null}
          <Table responsive hover className="card-ars">
            <thead><tr><th>Student</th><th>Assignments %</th><th>Quizzes %</th><th>Final</th><th>Comment</th></tr></thead>
            <tbody>
              {grades.rows.map((r) => (
                <tr key={r.student_id}>
                  <td>{r.name}<div className="small text-muted">{r.email}</div></td>
                  <td>{r.assignment_pct ?? "—"}</td>
                  <td>{r.quiz_pct ?? "—"}</td>
                  <td>{r.final ?? "—"}</td>
                  <td>{r.comment || "—"}</td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      ) : null}
    </div>
  );
}
