import React from "react";

export default function ResumeSectionsGrid({ analysis }) {
  if (!analysis) return null;
  const blocks = [
    { title: "Education", items: analysis.education || [] },
    { title: "Certifications", items: analysis.certifications || [] },
    { title: "Experience", items: analysis.experience || [] },
    { title: "Projects", items: analysis.projects || [] },
  ];
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
      {blocks.map((blk) => (
        <div key={blk.title} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
          <div className="font-semibold text-slate-800 mb-1">{blk.title}</div>
          <ul className="list-disc list-inside text-slate-600 space-y-0.5">
            {(blk.items.length ? blk.items.slice(0, 4) : ["None detected"]).map((it, idx) => (
              <li key={idx}>{it}</li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}
