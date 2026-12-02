import { useEffect, useState } from "react";
import { Alert, Button, Form } from "react-bootstrap";
import { useNavigate, useParams } from "react-router-dom";
import api from "../api/client";

export default function TakeQuiz() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [attempt, setAttempt] = useState(null);
  const [answers, setAnswers] = useState({});
  const [seconds, setSeconds] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    api.post(`/quizzes/${id}/start/`)
      .then((res) => {
        setAttempt(res.data);
        setSeconds(res.data.remaining_seconds);
      })
      .catch((err) => setError(err.response?.data?.error || "Cannot start quiz"));
  }, [id]);

  useEffect(() => {
    if (!attempt || seconds <= 0) return undefined;
    const t = setInterval(() => {
      setSeconds((s) => {
        if (s <= 1) {
          submit(true);
          return 0;
        }
        return s - 1;
      });
    }, 1000);
    return () => clearInterval(t);
  }, [attempt]);

  const submit = async (auto) => {
    if (!attempt) return;
    const payload = {
      answers: (attempt.questions || []).map((q) => ({
        question: q.id,
        choice: answers[q.id]?.choice || null,
        text: answers[q.id]?.text || "",
      })),
    };
    try {
      await api.post(`/quizzes/${id}/submit/`, payload);
      navigate(`/quizzes/${id}/results`);
    } catch (err) {
      if (!auto) setError(err.response?.data?.error || "Submit failed");
    }
  };

  if (error) return <Alert variant="danger">{error}</Alert>;
  if (!attempt) return <p>Starting quiz…</p>;

  return (
    <div style={{ maxWidth: 720 }}>
      <h1 className="page-title">Quiz in progress</h1>
      <p className="text-danger fw-semibold">Time left: {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}</p>
      {(attempt.questions || []).map((q) => (
        <div key={q.id} className="card-ars p-3 mb-3">
          <div className="fw-semibold mb-2">{q.prompt} <span className="small text-muted">({q.points} pts)</span></div>
          {q.qtype === "short" || q.qtype === "essay" ? (
            <Form.Control
              as="textarea"
              rows={q.qtype === "essay" ? 4 : 2}
              onChange={(e) => setAnswers({ ...answers, [q.id]: { text: e.target.value } })}
            />
          ) : (
            (q.choices || []).map((c) => (
              <Form.Check
                key={c.id}
                type="radio"
                name={`q-${q.id}`}
                label={c.text}
                onChange={() => setAnswers({ ...answers, [q.id]: { choice: c.id } })}
              />
            ))
          )}
        </div>
      ))}
      <Button style={{ background: "#1b365d", border: 0 }} onClick={() => submit(false)}>Submit</Button>
    </div>
  );
}
