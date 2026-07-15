"use client";

import { useEffect, useState } from "react";
import { api, Supplier } from "@/lib/api";

const INDIAN_STATES = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
  "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
  "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
  "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan",
  "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
  "Uttarakhand", "West Bengal",
];

export default function SuppliersPage() {
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [state, setState] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    const params = new URLSearchParams();
    if (state) params.set("state", state);
    api
      .get<Supplier[]>(`/api/v1/suppliers?${params.toString()}`)
      .then(setSuppliers)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [state]);

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">Suppliers</h1>

      <div className="mt-6 flex flex-wrap items-center gap-3">
        <span className="text-sm text-zinc-500">Filter by state:</span>
        <button
          onClick={() => setState(null)}
          className={
            "rounded-full border px-3 py-1 text-sm transition " +
            (!state
              ? "border-brand bg-brand text-white"
              : "border-zinc-300 bg-white text-zinc-700 hover:border-brand hover:text-brand")
          }
        >
          All states
        </button>
        {INDIAN_STATES.map((s) => (
          <button
            key={s}
            onClick={() => setState(s)}
            className={
              "rounded-full border px-3 py-1 text-sm transition " +
              (state === s
                ? "border-brand bg-brand text-white"
                : "border-zinc-300 bg-white text-zinc-700 hover:border-brand hover:text-brand")
            }
          >
            {s}
          </button>
        ))}
      </div>

      {error && <p className="mt-6 text-red-600">{error}</p>}

      {loading ? (
        <p className="mt-10 text-zinc-500">Loading…</p>
      ) : suppliers.length === 0 ? (
        <p className="mt-10 text-zinc-500">No suppliers found{state ? ` in ${state}` : ""}.</p>
      ) : (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {suppliers.map((s) => (
            <div
              key={s.supplier_id}
              className="rounded-lg border border-zinc-200 bg-white p-5"
            >
              <h3 className="font-semibold text-zinc-900">{s.name}</h3>
              <p className="mt-1 text-sm text-zinc-500">
                {s.city}{s.state ? `, ${s.state}` : ""}
              </p>
              {s.contact_email && (
                <p className="mt-3 text-xs text-zinc-400">{s.contact_email}</p>
              )}
              {s.contact_phone && (
                <p className="text-xs text-zinc-400">{s.contact_phone}</p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
