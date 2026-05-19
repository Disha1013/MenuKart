"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, Recipe } from "@/lib/api";

const DIETS = ["veg", "vegan", "jain", "halal"];
const CUISINES = ["north-indian", "south-indian", "bengali", "gujarati", "maharashtrian", "punjabi", "snack", "sweet"];

export default function RecipesPage() {
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [diet, setDiet] = useState<string | null>(null);
  const [cuisine, setCuisine] = useState<string | null>(null);

  useEffect(() => {
    const params = new URLSearchParams({ limit: "100" });
    if (q) params.set("q", q);
    if (diet) params.set("diet", diet);
    if (cuisine) params.set("cuisine", cuisine);

    setLoading(true);
    setError(null);
    api
      .get<Recipe[]>(`/api/v1/recipes?${params.toString()}`)
      .then(setRecipes)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [q, diet, cuisine]);

  return (
    <div className="mx-auto max-w-6xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">Recipes</h1>

      <div className="mt-6 flex flex-col gap-4 md:flex-row md:items-center">
        <input
          type="search"
          placeholder="Search recipes (full-text)"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          className="w-full rounded-md border border-zinc-300 bg-white px-4 py-2 outline-none focus:border-brand md:max-w-sm"
        />
        <div className="flex flex-wrap gap-2">
          <Chip label="All cuisines" active={!cuisine} onClick={() => setCuisine(null)} />
          {CUISINES.map((c) => (
            <Chip key={c} label={c} active={cuisine === c} onClick={() => setCuisine(c)} />
          ))}
        </div>
      </div>

      <div className="mt-3 flex flex-wrap gap-2">
        <Chip label="Any diet" active={!diet} onClick={() => setDiet(null)} />
        {DIETS.map((d) => (
          <Chip key={d} label={d} active={diet === d} onClick={() => setDiet(d)} />
        ))}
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
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Chip({ label, active, onClick }: { label: string; active: boolean; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className={
        "rounded-full border px-3 py-1 text-sm transition " +
        (active
          ? "border-brand bg-brand text-white"
          : "border-zinc-300 bg-white text-zinc-700 hover:border-brand hover:text-brand")
      }
    >
      {label}
    </button>
  );
}
