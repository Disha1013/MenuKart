"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, Recipe } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

export default function AdminRecipesPage() {
  const router = useRouter();
  const { user, loading: authLoading } = useAuth();
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [tab, setTab] = useState<"pending" | "approved" | "rejected">("pending");
  const [loading, setLoading] = useState(true);
  const [actionId, setActionId] = useState<string | null>(null);

  useEffect(() => {
    if (!authLoading && (!user || user.role !== "admin")) router.push("/");
  }, [user, authLoading, router]);

  useEffect(() => {
    if (!user || user.role !== "admin") return;
    setLoading(true);
    api.get<Recipe[]>(`/api/v1/admin/recipes?recipe_status=${tab}`)
      .then(setRecipes)
      .catch(() => setRecipes([]))
      .finally(() => setLoading(false));
  }, [tab, user]);

  const act = async (id: string, action: "approve" | "reject") => {
    setActionId(id);
    try {
      await api.post(`/api/v1/admin/recipes/${id}/${action}`);
      setRecipes((prev) => prev.filter((r) => r.recipe_id !== id));
    } catch (e) {
      alert(e instanceof Error ? e.message : "Action failed");
    } finally {
      setActionId(null);
    }
  };

  if (authLoading) return <div className="mx-auto max-w-4xl px-6 py-10 text-zinc-500">Loading…</div>;

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">Admin — Recipe Review</h1>

      <div className="mt-6 flex gap-2 border-b border-zinc-200">
        {(["pending", "approved", "rejected"] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)}
            className={"px-4 py-2 text-sm font-medium capitalize transition border-b-2 -mb-px " +
              (tab === t ? "border-brand text-brand" : "border-transparent text-zinc-500 hover:text-zinc-800")}>
            {t}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="mt-10 text-zinc-500">Loading…</p>
      ) : recipes.length === 0 ? (
        <p className="mt-10 text-zinc-500">No {tab} recipes.</p>
      ) : (
        <ul className="mt-6 space-y-4">
          {recipes.map((r) => (
            <li key={r.recipe_id} className="rounded-lg border border-zinc-200 bg-white p-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <h3 className="font-semibold text-zinc-900">{r.name}</h3>
                  <p className="mt-0.5 text-xs text-zinc-500">
                    {r.cuisine} {r.origin_state ? `· ${r.origin_state}` : ""} · {r.calories_per_serving} kcal
                  </p>
                  {r.description && <p className="mt-2 text-sm text-zinc-600">{r.description}</p>}
                  {r.dietary_tags.length > 0 && (
                    <div className="mt-2 flex gap-1">
                      {r.dietary_tags.map((t) => (
                        <span key={t} className="rounded bg-zinc-100 px-2 py-0.5 text-xs text-zinc-600">{t}</span>
                      ))}
                    </div>
                  )}
                </div>
                {tab === "pending" && (
                  <div className="flex gap-2 shrink-0">
                    <button onClick={() => act(r.recipe_id, "approve")} disabled={actionId === r.recipe_id}
                      className="rounded-md bg-green-600 px-4 py-2 text-sm text-white hover:bg-green-700 disabled:opacity-50">
                      Approve
                    </button>
                    <button onClick={() => act(r.recipe_id, "reject")} disabled={actionId === r.recipe_id}
                      className="rounded-md bg-red-600 px-4 py-2 text-sm text-white hover:bg-red-700 disabled:opacity-50">
                      Reject
                    </button>
                  </div>
                )}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
