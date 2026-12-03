import React from "react";

export default function CounselorNoteCard({ note }) {
  return (
    <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
      <div className="text-xs font-bold text-slate-900">{note.title}</div>
      <div className="text-[11px] text-slate-500 mt-0.5">Student: {note.student_name}</div>
      <p className="text-xs text-slate-600 mt-1.5">{note.content}</p>
    </div>
  );
}
