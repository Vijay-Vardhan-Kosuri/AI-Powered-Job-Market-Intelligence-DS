import React, { useEffect, useState } from "react";
import { BookOpen, Calendar, UserCheck } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export function CounselorOverview() {
  const [students, setStudents] = useState([]);
  useEffect(() => {
    api.get("/counselor/students/").then((res) => setStudents(res.data || [])).catch(() => {});
  }, []);

  return (
    <DashboardLayout title="Career Counselor Overview" subtitle="Monitor assigned students, resume evaluations, and skill gaps">
      <div className="space-y-4">
        {students.map((st) => (
          <div key={st.student_id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2.5">
                <UserCheck className="w-5 h-5 text-teal-600" />
                <div>
                  <h3 className="font-bold text-slate-900">{st.full_name}</h3>
                  <div className="text-xs text-slate-500">{st.email} | Target: {st.target_role || "TBD"}</div>
                </div>
              </div>
              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-teal-50 text-teal-700 border border-teal-200">
                Readiness: {st.career_readiness_score}%
              </span>
            </div>
            <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                <strong>Resume Track:</strong> {st.predicted_role || "Not analyzed"} ({st.skills_found} skills)
              </div>
              <div className="p-3 rounded-lg bg-amber-50 border border-amber-200 text-amber-900">
                <strong>Missing Skills:</strong> {(st.missing_skills || []).join(", ") || "None"}
              </div>
            </div>
          </div>
        ))}
        {students.length === 0 && (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
            No students currently assigned to your counselor profile.
          </div>
        )}
      </div>
    </DashboardLayout>
  );
}

export function CounselorWorkspacePage() {
  const [students, setStudents] = useState([]);
  const [workspace, setWorkspace] = useState({ notes: [], sessions: [] });
  const [selectedStudentId, setSelectedStudentId] = useState("");
  const [noteTitle, setNoteTitle] = useState("");
  const [noteContent, setNoteContent] = useState("");
  const [sessionTopic, setSessionTopic] = useState("");

  const loadWorkspace = () => {
    api.get("/counselor/workspace/").then((res) => setWorkspace(res.data || { notes: [], sessions: [] })).catch(() => {});
  };

  useEffect(() => {
    api.get("/counselor/students/").then((res) => {
      const list = res.data || [];
      setStudents(list);
      if (list.length) setSelectedStudentId(String(list[0].student_id));
    }).catch(() => {});
    loadWorkspace();
  }, []);

  const addNote = async (e) => {
    e.preventDefault();
    if (!selectedStudentId) return;
    await api.post("/counselor/workspace/", {
      record_type: "note",
      student_id: Number(selectedStudentId),
      title: noteTitle,
      content: noteContent,
    });
    setNoteTitle("");
    setNoteContent("");
    loadWorkspace();
  };

  const addSession = async (e) => {
    e.preventDefault();
    if (!selectedStudentId) return;
    await api.post("/counselor/workspace/", {
      record_type: "session",
      student_id: Number(selectedStudentId),
      topic: sessionTopic,
    });
    setSessionTopic("");
    loadWorkspace();
  };

  return (
    <DashboardLayout title="Counselor Notes & Sessions" subtitle="Document personalized guidance and schedule sessions for assigned students">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <form onSubmit={addNote} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <BookOpen className="w-4 h-4 text-teal-600" /> Add Counselor Note
            </h2>
            <select value={selectedStudentId} onChange={(e) => setSelectedStudentId(e.target.value)} className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white">
              {students.map((s) => <option key={s.student_id} value={s.student_id}>{s.full_name}</option>)}
            </select>
            <input required value={noteTitle} onChange={(e) => setNoteTitle(e.target.value)} placeholder="Note title" className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <textarea required rows={3} value={noteContent} onChange={(e) => setNoteContent(e.target.value)} placeholder="Personalized recommendations and next steps..." className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold">Save Note</button>
          </form>

          <form onSubmit={addSession} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <Calendar className="w-4 h-4 text-teal-600" /> Schedule Guidance Session
            </h2>
            <input required value={sessionTopic} onChange={(e) => setSessionTopic(e.target.value)} placeholder="Session topic (e.g. Portfolio & Mock Interview)" className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm" />
            <button type="submit" className="px-4 py-2 rounded-lg bg-slate-800 text-white text-xs font-semibold">Schedule Session</button>
          </form>
        </div>

        <div className="space-y-4">
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 mb-3">Recent Notes</h3>
            <div className="space-y-2.5">
              {workspace.notes.map((n) => (
                <div key={n.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                  <div className="text-xs font-bold text-slate-900">{n.title} — {n.student_name}</div>
                  <p className="text-xs text-slate-600 mt-1">{n.content}</p>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 mb-3">Scheduled Sessions</h3>
            <div className="space-y-2">
              {workspace.sessions.map((s) => (
                <div key={s.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                  <strong>{s.topic}</strong> — {s.student_name} ({s.status})
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
