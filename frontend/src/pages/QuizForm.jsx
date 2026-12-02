import { useEffect, useState } from "react";
import { Alert, Button, Form } from "react-bootstrap";
import { useNavigate, useSearchParams } from "react-router-dom";
import api from "../api/client";

const emptyQuestion = () => ({
  qtype: "mcq",
  prompt: "",
  points: 5,
  choices: [
    { text: "Option A", is_correct: true },
    { text: "Option B", is_correct: false },
  ],
});

export default function QuizForm() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [classes, setClasses] = useState([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    classroom: params.get("class") || "",
    title: "",
    instructions: "",
    time_limit_minutes: 15,
    max_score: 10,
    questions: [emptyQuestion()],
  });

  useEffect(() => {
    api.get("/classes/").then((res) => setClasses(res.data));
  }, []);

  const setQ = (i, patch) => {
    const questions = form.questions.map((q, idx) => (idx === i ? { ...q, ...patch } : q));
    setForm({ ...form, questions });
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const payload = {
        ...form,
        classroom: Number(form.classroom),
        published: true,
      };
      const res = await api.post("/quizzes/", payload);
      navigate(`/quizzes/${res.data.id}/results`);
    } catch (err) {
      setError(err.response?.data?.error || JSON.stringify(err.response?.data) || "Save failed");
    }
  };

  return (
    <div style={{ maxWidth: 760 }}>
      <h1 className="page-title">Create quiz</h1>
      {error ? <Alert variant="danger">{error}</Alert> : null}
      <Form className="card-ars p-4" onSubmit={submit}>
        <Form.Group className="mb-3">
          <Form.Label>Class</Form.Label>
          <Form.Select required value={form.classroom} onChange={(e) => setForm({ ...form, classroom: e.target.value })}>
            <option value="">Select</option>
            {classes.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </Form.Select>
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Title</Form.Label>
          <Form.Control required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        </Form.Group>
        <Form.Group className="mb-3">
          <Form.Label>Instructions</Form.Label>
          <Form.Control as="textarea" rows={2} value={form.instructions} onChange={(e) => setForm({ ...form, instructions: e.target.value })} />
        </Form.Group>
        <div className="row g-2 mb-3">
          <div className="col"><Form.Label>Time limit (min)</Form.Label><Form.Control type="number" value={form.time_limit_minutes} onChange={(e) => setForm({ ...form, time_limit_minutes: Number(e.target.value) })} /></div>
          <div className="col"><Form.Label>Max score</Form.Label><Form.Control type="number" value={form.max_score} onChange={(e) => setForm({ ...form, max_score: Number(e.target.value) })} /></div>
        </div>
        {form.questions.map((q, i) => (
          <Cardish key={i} q={q} i={i} setQ={setQ} />
        ))}
        <Button type="button" variant="outline-secondary" className="me-2" onClick={() => setForm({ ...form, questions: [...form.questions, emptyQuestion()] })}>
          Add question
        </Button>
        <Button type="submit" style={{ background: "#1b365d", border: 0 }}>Publish quiz</Button>
      </Form>
    </div>
  );
}

function Cardish({ q, i, setQ }) {
  return (
    <div className="border rounded p-3 mb-3">
      <Form.Select className="mb-2" value={q.qtype} onChange={(e) => setQ(i, { qtype: e.target.value })}>
        <option value="mcq">Multiple choice</option>
        <option value="true_false">True / False</option>
        <option value="short">Short answer</option>
        <option value="essay">Essay</option>
      </Form.Select>
      <Form.Control className="mb-2" placeholder="Prompt" value={q.prompt} onChange={(e) => setQ(i, { prompt: e.target.value })} />
      <Form.Control className="mb-2" type="number" value={q.points} onChange={(e) => setQ(i, { points: Number(e.target.value) })} />
      {(q.qtype === "mcq" || q.qtype === "true_false") ? (
        (q.choices || []).map((c, ci) => (
          <div className="d-flex gap-2 mb-1" key={ci}>
            <Form.Control value={c.text} onChange={(e) => {
              const choices = q.choices.map((ch, idx) => idx === ci ? { ...ch, text: e.target.value } : ch);
              setQ(i, { choices });
            }} />
            <Form.Check
              type="checkbox"
              label="Correct"
              checked={c.is_correct}
              onChange={(e) => {
                const choices = q.choices.map((ch, idx) => ({ ...ch, is_correct: idx === ci ? e.target.checked : (q.qtype === "mcq" ? ch.is_correct : false) }));
                setQ(i, { choices });
              }}
            />
          </div>
        ))
      ) : null}
    </div>
  );
}
