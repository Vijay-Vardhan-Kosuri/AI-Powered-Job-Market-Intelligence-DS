import React from "react";
import { Search } from "lucide-react";

export default function SearchInput({ value, onChange, placeholder = "Search..." }) {
  return (
    <div className="flex items-center gap-2 px-3 py-2 rounded-lg border border-slate-300 bg-white focus-within:border-teal-500">
      <Search className="w-4 h-4 text-slate-400 shrink-0" />
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full text-sm text-slate-900 placeholder-slate-400 focus:outline-none"
      />
    </div>
  );
}
