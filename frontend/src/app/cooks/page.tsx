"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";

interface CookOut {
  user_id: string;
  name: string;
  recipe_count: number;
  specialties: string[];
}

const AVATARS = ["👨‍🍳", "👩‍🍳", "🧑‍🍳"];

export default function CooksPage() {
  const [cooks, setCooks] = useState<CookOut[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<CookOut[]>("/api/v1/cooks")
      .then(setCooks)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-zinc-900">Local Cook Network</h1>
        <p className="mt-2 text-zinc-500">
          Community chefs sharing authentic home-style recipes. Each cook brings a unique regional flavour.
        </p>
      </div>

      {/* How it works */}
      <div className="mb-8 rounded-xl border border-zinc-200 bg-zinc-50 p-6">
        <h2 className="font-semibold text-zinc-800">How the cook network works</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-3 text-sm text-zinc-600">
          <div className="flex gap-3">
            <span className="text-xl">📝</span>
            <div>
              <p className="font-medium text-zinc-800">Cooks submit recipes</p>
              <p>Home chefs upload recipes with ingredients, method, and optional video.</p>
            </div>
          </div>
          <div className="flex gap-3">
            <span className="text-xl">✅</span>
            <div>
              <p className="font-medium text-zinc-800">We review & approve</p>
              <p>Our team verifies nutritional accuracy and ingredient quality before listing.</p>
            </div>
          </div>
          <div className="flex gap-3">
            <span className="text-xl">💰</span>
            <div>
              <p className="font-medium text-zinc-800">Cooks earn commissions</p>
              <p>Every bundle sold earns the cook a 10% commission, paid monthly.</p>
            </div>
          </div>
        </div>
        <div className="mt-4 flex gap-3">
          <Link
            href="/recipes/submit"
            className="rounded-md bg-brand px-5 py-2 text-sm text-white hover:opacity-90"
          >
            Join as a cook →
          </Link>
        </div>
      </div>

      {loading && <p className="text-zinc-500">Loading cooks…</p>}

      {!loading && cooks.length === 0 && (
        <div className="rounded-xl border border-zinc-200 bg-zinc-50 p-10 text-center">
          <p className="text-zinc-500">No cooks have joined yet.</p>
          <p className="mt-1 text-sm text-zinc-400">
            Be the first!{" "}
            <Link href="/recipes/submit" className="text-brand hover:underline">
              Submit a recipe
            </Link>{" "}
            to join our network.
          </p>
        </div>
      )}

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {cooks.map((cook, i) => (
          <div key={cook.user_id} className="rounded-xl border border-zinc-200 bg-white p-5">
            <div className="flex items-center gap-3">
              <span className="text-4xl">{AVATARS[i % AVATARS.length]}</span>
              <div>
                <p className="font-semibold text-zinc-900">{cook.name}</p>
                <p className="text-xs text-zinc-500">
                  {cook.recipe_count} recipe{cook.recipe_count !== 1 ? "s" : ""} approved
                </p>
              </div>
            </div>

            {cook.specialties.length > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {cook.specialties.map((s) => (
                  <span key={s} className="rounded-full bg-brand/10 px-2.5 py-0.5 text-xs text-brand">
                    {s}
                  </span>
                ))}
              </div>
            )}

            <Link
              href={`/recipes?q=${encodeURIComponent(cook.name)}`}
              className="mt-4 block w-full rounded-md border border-brand py-2 text-center text-sm text-brand hover:bg-brand hover:text-white transition"
            >
              View recipes
            </Link>
          </div>
        ))}
      </div>
    </div>
  );
}
