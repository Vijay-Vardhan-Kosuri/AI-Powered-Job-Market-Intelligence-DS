import React from "react";

export default function LoadingCard({ lines = 3 }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3 animate-pulse">
      <div className="h-4 bg-slate-200 rounded w-1/3" />
      {Array.from({ length: lines }).map((_, idx) => (
        <div key={idx} className="h-3 bg-slate-100 rounded w-full" />
      ))}
    </div>
  );
}
