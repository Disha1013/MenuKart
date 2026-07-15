"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Recipe } from "@/lib/api";

const DIETS = ["veg", "vegan", "jain", "halal"];
const CUISINES = ["north-indian", "south-indian", "bengali", "gujarati", "maharashtrian", "punjabi", "snack", "sweet"];
const STATES = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
  "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
  "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
  "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
  "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
  "Andaman and Nicobar Islands", "Chandigarh", "Delhi",
  "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
];

export default function RecipesPage() {
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [diet, setDiet] = useState("");
  const [cuisine, setCuisine] = useState("");
  const [state, setState] = useState("");

  useEffect(() => {
    const params = new URLSearchParams({ limit: "100" });
    if (q) params.set("q", q);
    if (diet) params.set("diet", diet);
    if (cuisine) params.set("cuisine", cuisine);
    if (state) params.set("state", state);

    setLoading(true);
    setError(null);
    api
      .get<Recipe[]>(`/api/v1/recipes?${params.toString()}`)
      .then(setRecipes)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [q, diet, cuisine, state]);

  const hasFilters = q || diet || cuisine || state;

  return (
    <div className="mx-auto max-w-6xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">Recipes</h1>

      <div className="mt-6 rounded-lg border border-zinc-200 bg-white p-4">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="flex flex-col gap-1">
            <label className="text-xs font-medium text-zinc-500 uppercase tracking-wide">Search</label>
            <input
              type="search"
              placeholder="Name or keyword…"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              className="rounded-md border border-zinc-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand"
            />
          </div>

          <div className="flex flex-col gap-1">
            <label className="text-xs font-medium text-zinc-500 uppercase tracking-wide">Cuisine</label>
            <select
              value={cuisine}
              onChange={(e) => setCuisine(e.target.value)}
              className="rounded-md border border-zinc-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand"
            >
              <option value="">All cuisines</option>
              {CUISINES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          <div className="flex flex-col gap-1">
            <label className="text-xs font-medium text-zinc-500 uppercase tracking-wide">Diet</label>
            <select
              value={diet}
              onChange={(e) => setDiet(e.target.value)}
              className="rounded-md border border-zinc-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand"
            >
              <option value="">Any diet</option>
              {DIETS.map((d) => (
                <option key={d} value={d}>{d}</option>
              ))}
            </select>
          </div>

          <div className="flex flex-col gap-1">
            <label className="text-xs font-medium text-zinc-500 uppercase tracking-wide">State</label>
            <select
              value={state}
              onChange={(e) => setState(e.target.value)}
              className="rounded-md border border-zinc-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand"
            >
              <option value="">All states</option>
              {STATES.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
        </div>

        {hasFilters && (
          <div className="mt-3 flex justify-end">
            <button
              onClick={() => { setQ(""); setDiet(""); setCuisine(""); setState(""); }}
              className="text-xs text-zinc-400 hover:text-brand"
            >
              Clear all filters
            </button>
          </div>
        )}
      </div>

      {error && <p className="mt-6 text-red-600">Error loading recipes: {error}</p>}
      {loading ? (
        <p className="mt-10 text-zinc-500">Loading…</p>
      ) : recipes.length === 0 ? (
        <p className="mt-10 text-zinc-500">No recipes match those filters.</p>
      ) : (
        <ul className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {recipes.map((r) => (
            <li key={r.recipe_id}>
              <Link
                href={`/recipes/${r.slug}`}
                className="block rounded-lg border border-zinc-200 bg-white p-5 transition hover:border-brand hover:shadow-sm"
              >
                <div className="flex items-center justify-between">
                  <h3 className="font-semibold text-zinc-900">{r.name}</h3>
                  <span className="text-xs uppercase tracking-wide text-zinc-500">{r.cuisine}</span>
                </div>
                {r.description && <p className="mt-2 line-clamp-2 text-sm text-zinc-600">{r.description}</p>}
                <div className="mt-4 flex items-center justify-between text-xs text-zinc-500">
                  <span>{r.calories_per_serving} kcal / serving</span>
                  <div className="flex gap-1">
                    {r.dietary_tags.map((t) => (
                      <span key={t} className="rounded bg-zinc-100 px-2 py-0.5">{t}</span>
                    ))}
                  </div>
                </div>
                {r.origin_state && (
                  <p className="mt-2 text-xs text-zinc-400">{r.origin_state}</p>
                )}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
