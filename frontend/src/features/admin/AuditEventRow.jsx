import React from "react";
import { formatShortDate } from "../../utils/formatters";

export default function AuditEventRow({ event }) {
  return (
    <tr className="border-b border-slate-100 text-xs">
      <td className="px-4 py-2.5 font-semibold text-slate-900">{event.action}</td>
      <td className="px-4 py-2.5 text-slate-600">{event.actor_email}</td>
      <td className="px-4 py-2.5 text-slate-600">{event.resource_type} #{event.resource_id}</td>
      <td className="px-4 py-2.5 text-slate-500">{formatShortDate(event.created_at)}</td>
    </tr>
  );
}
