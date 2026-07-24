"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";

interface RecipeOut {
  recipe_id: string;
  name: string;
  slug: string;
  cuisine: string;
  calories_per_serving: number;
  dietary_tags: string[];
  day_of_plan: number;
}

interface HealthPackOut {
  health_pack_id: string;
  name: string;
  condition: string;
  description: string | null;
  price: number;
  recipes: RecipeOut[];
}

const CONDITION_META: Record<string, { icon: string; color: string; tagline: string }> = {
  diabetes:  { icon: "🩸", color: "bg-blue-50 border-blue-200",   tagline: "Low-GI, fibre-rich meals to manage blood sugar" },
  kidney:    { icon: "🫘", color: "bg-purple-50 border-purple-200", tagline: "Low-sodium, low-phosphorus recipes for kidney health" },
  obesity:   { icon: "🥗", color: "bg-green-50 border-green-200",  tagline: "Calorie-smart, high-protein bundles for healthy weight" },
  cancer:    { icon: "🎗️", color: "bg-rose-50 border-rose-200",    tagline: "Antioxidant-rich, nourishing meals for recovery support" },
  pregnancy: { icon: "🤰", color: "bg-amber-50 border-amber-200",  tagline: "Folate-rich, iron-packed nutrition for mother and baby" },
};

export default function HealthPacksPage() {
  const [packs, setPacks] = useState<HealthPackOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<HealthPackOut[]>("/api/v1/health-packs")
      .then(setPacks)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-zinc-900">Health Condition Meal Kits</h1>
        <p className="mt-2 text-zinc-500">
          Dietician-certified, condition-specific recipe bundles. Fresh ingredients, portioned precisely for your needs.
        </p>
      </div>

      {loading && <p className="text-zinc-500">Loading health packs…</p>}
      {error && <p className="text-red-600">{error}</p>}

      {!loading && !error && packs.length === 0 && (
        <div className="rounded-lg border border-zinc-200 bg-zinc-50 px-6 py-10 text-center">
          <p className="text-zinc-500">Health packs are being curated by our dieticians.</p>
          <p className="mt-1 text-sm text-zinc-400">Check back soon — we're launching 5 condition-specific kits.</p>
        </div>
      )}

      <div className="grid gap-6 sm:grid-cols-2">
        {packs.map((pack) => {
          const meta = CONDITION_META[pack.condition] ?? { icon: "🍱", color: "bg-zinc-50 border-zinc-200", tagline: "" };
          const isOpen = expanded === pack.health_pack_id;
          return (
            <div
              key={pack.health_pack_id}
              className={`rounded-xl border p-6 ${meta.color} transition-all`}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-3">
                  <span className="text-3xl">{meta.icon}</span>
                  <div>
                    <h2 className="font-semibold text-zinc-900">{pack.name}</h2>
                    <p className="text-xs capitalize text-zinc-500">{pack.condition} care</p>
                  </div>
                </div>
                <span className="shrink-0 text-lg font-bold text-brand">₹{pack.price.toFixed(0)}/wk</span>
              </div>

              <p className="mt-3 text-sm text-zinc-600">{pack.description || meta.tagline}</p>

              <div className="mt-4 flex items-center justify-between">
                <span className="text-xs text-zinc-400">{pack.recipes.length} recipes included</span>
                <button
                  onClick={() => setExpanded(isOpen ? null : pack.health_pack_id)}
                  className="text-sm font-medium text-brand hover:underline"
                >
                  {isOpen ? "Hide recipes ↑" : "See recipes ↓"}
                </button>
              </div>

              {isOpen && pack.recipes.length > 0 && (
                <ul className="mt-4 divide-y divide-zinc-200 rounded-lg bg-white/70 px-4">
                  {pack.recipes.map((r) => (
                    <li key={r.recipe_id} className="flex items-center justify-between py-2.5">
                      <div>
                        <span className="text-xs font-medium text-zinc-400">Day {r.day_of_plan} · </span>
                        <Link href={`/recipes/${r.slug}`} className="text-sm font-medium text-zinc-800 hover:text-brand">
                          {r.name}
                        </Link>
                        <p className="text-xs text-zinc-400">{r.cuisine} · {r.calories_per_serving} kcal</p>
                      </div>
                      <Link
                        href={`/recipes/${r.slug}`}
                        className="ml-4 shrink-0 rounded-md border border-brand px-2.5 py-1 text-xs text-brand hover:bg-brand hover:text-white transition"
                      >
                        View
                      </Link>
                    </li>
                  ))}
                </ul>
              )}

              <Link
                href="/subscriptions"
                className="mt-4 block w-full rounded-md bg-brand py-2 text-center text-sm text-white hover:opacity-90"
              >
                Subscribe to this pack
              </Link>
            </div>
          );
        })}
      </div>

      {/* Static fallback cards so page always has content even before seeding */}
      {!loading && packs.length === 0 && (
        <div className="mt-6 grid gap-6 sm:grid-cols-2">
          {Object.entries(CONDITION_META).map(([condition, meta]) => (
            <div key={condition} className={`rounded-xl border p-6 ${meta.color}`}>
              <div className="flex items-center gap-3">
                <span className="text-3xl">{meta.icon}</span>
                <div>
                  <h2 className="font-semibold capitalize text-zinc-900">{condition} Care Kit</h2>
                  <p className="text-xs text-zinc-500">Coming soon</p>
                </div>
              </div>
              <p className="mt-3 text-sm text-zinc-600">{meta.tagline}</p>
              <Link
                href="/subscriptions"
                className="mt-4 block w-full rounded-md bg-brand py-2 text-center text-sm text-white hover:opacity-90"
              >
                Subscribe
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
