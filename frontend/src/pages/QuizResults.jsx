import { useEffect, useState } from "react";
import { Button, Form, Table } from "react-bootstrap";
import { useParams } from "react-router-dom";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function QuizResults() {
  const { id } = useParams();
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [manual, setManual] = useState({});

  const load = () => api.get(`/quizzes/${id}/results/`).then((res) => setData(res.data));
  useEffect(() => { load(); }, [id]);

  if (!data) return <p>Loading…</p>;

  if (user.role === "student") {
    return (
      <div>
        <h1 className="page-title">Your result</h1>
        <p>Score: {data.score} (auto {data.auto_score})</p>
        {(data.answers || []).map((a) => (
          <div key={a.question} className="card-ars p-3 mb-2">
            Question {a.question}: {a.is_correct == null ? "Awaiting teacher mark" : a.is_correct ? "Correct" : "Incorrect"}
            {a.awarded_points != null ? ` · ${a.awarded_points} pts` : ""}
          </div>
        ))}
      </div>
    );
  }

  const grade = async (attemptId) => {
    const answers = Object.entries(manual)
      .filter(([k]) => k.startsWith(`${attemptId}-`))
      .map(([k, v]) => ({ question: Number(k.split("-")[1]), awarded_points: Number(v) }));
    await api.post(`/quizzes/attempts/${attemptId}/grade/`, { answers });
    load();
  };

  return (
    <div>
      <h1 className="page-title">Quiz results</h1>
      {(Array.isArray(data) ? data : []).map((a) => (
        <div key={a.id} className="card-ars p-3 mb-3">
          <h5>{a.name} — {a.score ?? "ungraded"} / auto {a.auto_score}</h5>
          <Table size="sm">
            <tbody>
              {(a.answers || []).map((ans) => (
                <tr key={ans.id}>
                  <td>{ans.prompt}</td>
                  <td>{ans.qtype}</td>
                  <td>{ans.text || ans.choice || "—"}</td>
                  <td>
                    {ans.qtype === "short" || ans.qtype === "essay" ? (
                      <Form.Control
                        type="number"
                        size="sm"
                        placeholder={`0–${ans.points}`}
                        onChange={(e) => setManual({ ...manual, [`${a.id}-${ans.question}`]: e.target.value })}
                      />
                    ) : (
                      ans.awarded_points
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
          <Button size="sm" onClick={() => grade(a.id)} style={{ background: "#1b365d", border: 0 }}>Save marks</Button>
        </div>
      ))}
    </div>
  );
}
