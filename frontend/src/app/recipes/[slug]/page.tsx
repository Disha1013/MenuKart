"use client";

import { use, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, Bundle, Recipe } from "@/lib/api";
import { useCart } from "@/context/CartContext";

const SERVING_OPTIONS = [2, 4, 6, 10];

export default function RecipeDetailPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = use(params);
  const router = useRouter();
  const { addItem } = useCart();

  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [servings, setServings] = useState(4);
  const [bundle, setBundle] = useState<Bundle | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<Recipe>(`/api/v1/recipes/by-slug/${slug}`)
      .then((r) => {
        setRecipe(r);
        setServings(r.servings_base);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [slug]);

  const generate = async () => {
    if (!recipe) return;
    setGenerating(true);
    setError(null);
    try {
      const b = await api.post<Bundle>("/api/v1/bundles/generate", {
        recipe_id: recipe.recipe_id,
        servings,
      });
      setBundle(b);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to generate bundle");
    } finally {
      setGenerating(false);
    }
  };

  const addToCart = () => {
    if (!recipe || !bundle) return;
    addItem({
      bundle_id: bundle.bundle_id,
      recipe_name: recipe.name,
      servings: bundle.servings,
      unit_price: parseFloat(bundle.total_price),
      quantity: 1,
    });
    router.push("/cart");
  };

  if (loading) return <div className="mx-auto max-w-3xl px-6 py-10 text-zinc-500">Loading…</div>;
  if (error && !recipe) return <div className="mx-auto max-w-3xl px-6 py-10 text-red-600">{error}</div>;
  if (!recipe) return null;

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <div className="flex items-baseline justify-between">
        <h1 className="text-3xl font-bold text-zinc-900">{recipe.name}</h1>
        <span className="text-sm uppercase tracking-wide text-zinc-500">{recipe.cuisine}</span>
      </div>
      {recipe.description && <p className="mt-3 text-zinc-700">{recipe.description}</p>}

      <div className="mt-4 flex flex-wrap gap-3 text-sm text-zinc-600">
        <span>{recipe.calories_per_serving} kcal / serving</span>
        <span>•</span>
        <span>Prep {recipe.prep_time_mins} min</span>
        <span>•</span>
        <span>Cook {recipe.cook_time_mins} min</span>
        {recipe.dietary_tags.length > 0 && (
          <>
            <span>•</span>
            <span>{recipe.dietary_tags.join(", ")}</span>
          </>
        )}
      </div>

      <div className="mt-8 rounded-lg border border-zinc-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-zinc-900">Choose serving size</h2>
        <div className="mt-4 flex flex-wrap gap-2">
          {SERVING_OPTIONS.map((n) => (
            <button
              key={n}
              onClick={() => { setServings(n); setBundle(null); }}
              className={
                "rounded-md border px-4 py-2 text-sm transition " +
                (servings === n
                  ? "border-brand bg-brand text-white"
                  : "border-zinc-300 bg-white text-zinc-700 hover:border-brand hover:text-brand")
              }
            >
              {n} people
            </button>
          ))}
        </div>
        <button
          onClick={generate}
          disabled={generating}
          className="mt-6 rounded-md bg-brand px-6 py-3 text-white shadow-sm hover:opacity-90 disabled:opacity-50"
        >
          {generating ? "Generating…" : "Generate bundle"}
        </button>
        {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
      </div>

      {bundle && (
        <div className="mt-8 rounded-lg border border-zinc-200 bg-white p-6">
          <div className="flex items-baseline justify-between">
            <h2 className="text-lg font-semibold text-zinc-900">
              Bundle for {bundle.servings} • {bundle.total_calories.toLocaleString()} kcal total
            </h2>
            <span className="text-2xl font-bold text-brand">₹{bundle.total_price}</span>
          </div>
          <ul className="mt-4 divide-y divide-zinc-100">
            {bundle.items.map((it) => (
              <li key={it.bundle_item_id} className="flex items-center justify-between py-2 text-sm">
                <div>
                  <span className="text-zinc-800 font-medium">{it.ingredient_name}</span>
                  {it.supplier_name && (
                    <span className="ml-2 text-xs text-zinc-400">via {it.supplier_name}</span>
                  )}
                </div>
                <div className="text-right">
                  <span className="font-mono text-zinc-600">{it.quantity} {it.unit}</span>
                  <span className="ml-3 font-medium text-zinc-800">₹{it.line_price}</span>
                </div>
              </li>
            ))}
          </ul>
          <button
            onClick={addToCart}
            className="mt-6 rounded-md bg-zinc-900 px-6 py-3 text-white hover:bg-zinc-800"
          >
            Add to cart
          </button>
        </div>
      )}
    </div>
  );
}
