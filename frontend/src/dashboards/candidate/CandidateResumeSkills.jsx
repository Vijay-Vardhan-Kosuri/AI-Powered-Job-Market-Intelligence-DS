import React, { useEffect, useState } from "react";
import { FileText, Plus, Trash2, Upload } from "lucide-react";
import DashboardLayout from "../../layouts/DashboardLayout";
import api from "../../services/api";

export function CandidateResumePage() {
  const [analyses, setAnalyses] = useState([]);
  const [file, setFile] = useState(null);
  const [rawText, setRawText] = useState("");
  const [uploading, setUploading] = useState(false);
  const [msg, setMsg] = useState("");

  const loadResumes = () => {
    api.get("/resumes/").then((res) => setAnalyses(res.data || [])).catch(() => {});
  };

  useEffect(() => {
    loadResumes();
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    setMsg("");
    setUploading(true);
    try {
      if (file) {
        const fd = new FormData();
        fd.append("file", file);
        await api.post("/resumes/", fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
      } else if (rawText.trim()) {
        await api.post("/resumes/", { raw_text: rawText, filename: "pasted_resume.txt" });
      } else {
        setMsg("Select a PDF/DOCX file or paste resume text.");
        setUploading(false);
        return;
      }
      setFile(null);
      setRawText("");
      setMsg("Resume analyzed and skills updated!");
      loadResumes();
    } catch (err) {
      setMsg(err.response?.data?.message || "Failed to analyze resume.");
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (resumeId) => {
    await api.delete(`/resumes/${resumeId}/`);
    loadResumes();
  };

  return (
    <DashboardLayout
      title="Resume Upload & NLP Analysis"
      subtitle="Upload PDF or DOCX resumes to extract skills, qualifications, and career classification"
    >
      <div className="space-y-6">
        <form onSubmit={handleUpload} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
          <h2 className="text-base font-bold text-slate-900">Upload New Resume</h2>
          {msg && (
            <div className="p-3 rounded-lg bg-teal-50 border border-teal-200 text-xs text-teal-800">{msg}</div>
          )}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <label className="flex flex-col items-center justify-center p-6 rounded-xl border-2 border-dashed border-slate-300 hover:border-teal-400 cursor-pointer bg-slate-50">
              <Upload className="w-6 h-6 text-teal-600 mb-2" />
              <span className="text-sm font-medium text-slate-700">
                {file ? file.name : "Choose PDF or DOCX file (max 5 MB)"}
              </span>
              <input
                type="file"
                accept=".pdf,.docx"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="hidden"
              />
            </label>

            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Or Paste Resume Text Directly
              </label>
              <textarea
                rows={4}
                value={rawText}
                onChange={(e) => setRawText(e.target.value)}
                placeholder="Paste resume content (skills, experience, education, projects)..."
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs focus:outline-none focus:border-teal-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={uploading}
            className="px-5 py-2.5 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold disabled:opacity-60"
          >
            {uploading ? "Analyzing Resume..." : "Analyze & Extract Skills"}
          </button>
        </form>

        {analyses.map((a) => (
          <div key={a.resume_id} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2.5">
                <FileText className="w-5 h-5 text-teal-600" />
                <div>
                  <div className="text-sm font-bold text-slate-900">{a.filename}</div>
                  <div className="text-xs text-slate-500">
                    Predicted Category: <strong>{a.predicted_role}</strong> ({a.confidence_score}% confidence) | {a.total_skills_found} skills detected
                  </div>
                </div>
              </div>
              <button
                onClick={() => handleDelete(a.resume_id)}
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-medium text-rose-600 hover:bg-rose-50 border border-rose-200"
              >
                <Trash2 className="w-3.5 h-3.5" /> Delete Resume
              </button>
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase text-slate-500 mb-2">Categorized Extracted Skills</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {Object.entries(a.categorized_skills || {}).map(([cat, sks]) => (
                  <div key={cat} className="p-3 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-xs font-semibold text-slate-700 mb-1.5">{cat}</div>
                    <div className="flex flex-wrap gap-1.5">
                      {sks.map((s) => (
                        <span key={s} className="px-2 py-0.5 rounded bg-white border border-slate-200 text-xs text-slate-800">
                          {s}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div className="p-3 rounded-lg border border-slate-200">
                <div className="font-semibold text-slate-800 mb-1">Education</div>
                <ul className="list-disc list-inside text-slate-600 space-y-0.5">
                  {(a.education?.length ? a.education : ["No degree section detected"]).map((it, i) => (
                    <li key={i}>{it}</li>
                  ))}
                </ul>
              </div>
              <div className="p-3 rounded-lg border border-slate-200">
                <div className="font-semibold text-slate-800 mb-1">Certifications</div>
                <ul className="list-disc list-inside text-slate-600 space-y-0.5">
                  {(a.certifications?.length ? a.certifications : ["None detected"]).map((it, i) => (
                    <li key={i}>{it}</li>
                  ))}
                </ul>
              </div>
              <div className="p-3 rounded-lg border border-slate-200">
                <div className="font-semibold text-slate-800 mb-1">Experience Highlights</div>
                <ul className="list-disc list-inside text-slate-600 space-y-0.5">
                  {(a.experience?.length ? a.experience.slice(0, 5) : ["None detected"]).map((it, i) => (
                    <li key={i}>{it}</li>
                  ))}
                </ul>
              </div>
              <div className="p-3 rounded-lg border border-slate-200">
                <div className="font-semibold text-slate-800 mb-1">Projects</div>
                <ul className="list-disc list-inside text-slate-600 space-y-0.5">
                  {(a.projects?.length ? a.projects.slice(0, 5) : ["None detected"]).map((it, i) => (
                    <li key={i}>{it}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        ))}
      </div>
    </DashboardLayout>
  );
}

export function CandidateSkillsPage() {
  const [profile, setProfile] = useState(null);
  const [taxonomy, setTaxonomy] = useState([]);
  const [selectedSkillId, setSelectedSkillId] = useState("");
  const [proficiency, setProficiency] = useState("");
  const [evidenceNote, setEvidenceNote] = useState("");

  const loadAll = () => {
    api.get("/candidate/profile/").then((res) => setProfile(res.data)).catch(() => {});
    api.get("/public/skills/").then((res) => setTaxonomy(res.data?.skills || [])).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleAddSkill = async (e) => {
    e.preventDefault();
    if (!selectedSkillId) return;
    await api.post("/candidate/skills/", {
      skill_id: Number(selectedSkillId),
      proficiency_level: proficiency || null,
      evidence_note: evidenceNote,
    });
    setSelectedSkillId("");
    setProficiency("");
    setEvidenceNote("");
    loadAll();
  };

  const handleDelete = async (id) => {
    await api.delete(`/candidate/skills/${id}/`);
    loadAll();
  };

  const grouped = (profile?.skills || []).reduce((acc, item) => {
    acc[item.category] = acc[item.category] || [];
    acc[item.category].push(item);
    return acc;
  }, {});

  return (
    <DashboardLayout
      title="My Skills & Evidence"
      subtitle="Review extracted skills, manually add skills, and attach optional evidence"
    >
      <div className="space-y-6">
        <form onSubmit={handleAddSkill} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-sm font-bold text-slate-900 mb-3">Add or Verify a Skill</h2>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <select
              value={selectedSkillId}
              onChange={(e) => setSelectedSkillId(e.target.value)}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
              required
            >
              <option value="">Select skill from taxonomy...</option>
              {taxonomy.map((s) => (
                <option key={s.id} value={s.id}>{s.name} ({s.category_name})</option>
              ))}
            </select>
            <select
              value={proficiency}
              onChange={(e) => setProficiency(e.target.value)}
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm bg-white"
            >
              <option value="">Proficiency (only if assessed)</option>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
            <input
              type="text"
              value={evidenceNote}
              onChange={(e) => setEvidenceNote(e.target.value)}
              placeholder="Evidence / project / certification note"
              className="px-3 py-2 rounded-lg border border-slate-300 text-sm"
            />
            <button
              type="submit"
              className="inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold"
            >
              <Plus className="w-4 h-4" /> Save Skill
            </button>
          </div>
          <p className="mt-2 text-[11px] text-slate-500">
            Note: Proficiency levels are only recorded when explicitly provided or verified with evidence — never guessed from resume keyword counts.
          </p>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {Object.entries(grouped).map(([category, items]) => (
            <div key={category} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h3 className="text-sm font-bold text-slate-900 mb-3">{category}</h3>
              <div className="space-y-2">
                {items.map((item) => (
                  <div key={item.id} className="flex items-center justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div>
                      <div className="text-sm font-medium text-slate-800">{item.name}</div>
                      <div className="text-[11px] text-slate-500">
                        Source: {item.source}
                        {item.proficiency_level ? ` | Level: ${item.proficiency_level}` : ""}
                        {item.evidence_note ? ` | ${item.evidence_note}` : ""}
                      </div>
                    </div>
                    <button
                      onClick={() => handleDelete(item.id)}
                      className="p-1.5 text-slate-400 hover:text-rose-600"
                      title="Remove skill"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </DashboardLayout>
  );
}
