"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api, Bundle, Recipe } from "@/lib/api";
import { useCart } from "@/context/CartContext";

const SERVING_OPTIONS = [2, 4, 6, 10];

interface Store {
  name: string;
  address: string;
  rating: number | null;
  maps_url: string;
}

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

  const [customServings, setCustomServings] = useState("");

  const [postcode, setPostcode] = useState("");
  const [stores, setStores] = useState<Store[] | null>(null);
  const [storeLoading, setStoreLoading] = useState(false);
  const [storeError, setStoreError] = useState<string | null>(null);
  const [selectedStore, setSelectedStore] = useState<Store | null>(null);

  const [leftovers, setLeftovers] = useState<{ name: string; slug: string; reason: string }[]>([]);

  useEffect(() => {
    if (!recipe) return;
    api
      .get<{ name: string; slug: string; reason: string }[]>(
        `/api/v1/recipes/${recipe.recipe_id}/leftover-suggestions`
      )
      .then(setLeftovers)
      .catch(() => {});
  }, [recipe]);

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

  const findStores = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!postcode.trim()) return;
    setStoreLoading(true);
    setStoreError(null);
    setStores(null);
    try {
      const data = await api.get<Store[]>(`/api/v1/stores/nearby?postcode=${encodeURIComponent(postcode.trim())}`);
      setStores(data);
    } catch (e) {
      setStoreError(e instanceof Error ? e.message : "Failed to find stores");
    } finally {
      setStoreLoading(false);
    }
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
        <div className="mt-4 flex flex-wrap items-center gap-2">
          {SERVING_OPTIONS.map((n) => (
            <button
              key={n}
              onClick={() => { setServings(n); setCustomServings(""); setBundle(null); }}
              className={
                "rounded-md border px-4 py-2 text-sm transition " +
                (servings === n && !customServings
                  ? "border-brand bg-brand text-white"
                  : "border-zinc-300 bg-white text-zinc-700 hover:border-brand hover:text-brand")
              }
            >
              {n} people
            </button>
          ))}
          <input
            type="number"
            min={1}
            max={100}
            placeholder="Custom"
            value={customServings}
            onChange={(e) => {
              const v = e.target.value;
              setCustomServings(v);
              const n = parseInt(v);
              if (n >= 1) { setServings(n); setBundle(null); }
            }}
            className="w-24 rounded-md border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-brand"
          />
        </div>
        <p className="mt-2 text-xs text-zinc-400">Selected: {servings} people</p>
        <button
          onClick={generate}
          disabled={generating}
          className="mt-4 rounded-md bg-brand px-6 py-3 text-white shadow-sm hover:opacity-90 disabled:opacity-50"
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
          {selectedStore && (
            <div className="mt-4 flex items-center gap-2 rounded-md border border-green-200 bg-green-50 px-3 py-2 text-sm text-green-800">
              <span className="font-medium">Pickup from:</span> {selectedStore.name}
              {selectedStore.address && <span className="text-green-600">— {selectedStore.address}</span>}
            </div>
          )}
          <button
            onClick={addToCart}
            className="mt-4 rounded-md bg-zinc-900 px-6 py-3 text-white hover:bg-zinc-800"
          >
            Add to cart
          </button>
        </div>
      )}

      <div className="mt-8 rounded-lg border border-zinc-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-zinc-900">Find nearby stores</h2>
        <p className="mt-1 text-sm text-zinc-500">Enter your postcode to find grocery stores near you where you can buy these ingredients.</p>
        <form onSubmit={findStores} className="mt-4 flex gap-2">
          <input
            value={postcode}
            onChange={(e) => setPostcode(e.target.value)}
            placeholder="e.g. 560001"
            maxLength={10}
            className="flex-1 rounded-md border border-zinc-300 px-3 py-2 text-sm outline-none focus:border-brand"
          />
          <button
            type="submit"
            disabled={storeLoading}
            className="rounded-md bg-brand px-5 py-2 text-sm text-white hover:opacity-90 disabled:opacity-50"
          >
            {storeLoading ? "Searching…" : "Search"}
          </button>
        </form>
        {storeError && <p className="mt-3 text-sm text-red-600">{storeError}</p>}
        {stores && stores.length === 0 && (
          <p className="mt-4 text-sm text-zinc-500">No stores found near this postcode.</p>
        )}
        {stores && stores.length > 0 && (
          <ul className="mt-4 divide-y divide-zinc-100">
            {stores.map((s, i) => {
              const isSelected = selectedStore?.name === s.name && selectedStore?.address === s.address;
              return (
                <li
                  key={i}
                  className={
                    "flex items-start justify-between gap-4 py-3 px-2 rounded-md transition " +
                    (isSelected ? "bg-green-50 ring-1 ring-green-300" : "hover:bg-zinc-50")
                  }
                >
                  <div className="flex-1">
                    <p className="font-medium text-zinc-900">{s.name}</p>
                    <p className="text-xs text-zinc-500">{s.address}</p>
                    {s.rating && <p className="mt-1 text-xs text-amber-600">★ {s.rating}</p>}
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <button
                      onClick={() => setSelectedStore(isSelected ? null : s)}
                      className={
                        "rounded-md border px-3 py-1.5 text-xs transition " +
                        (isSelected
                          ? "border-green-500 bg-green-500 text-white"
                          : "border-zinc-300 text-zinc-700 hover:border-brand hover:text-brand")
                      }
                    >
                      {isSelected ? "Selected" : "Select"}
                    </button>
                    <a
                      href={s.maps_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded-md border border-zinc-300 px-3 py-1.5 text-xs text-zinc-700 hover:border-brand hover:text-brand"
                    >
                      View on Maps
                    </a>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {/* QR Code */}
      {bundle?.qr_code_url && (
        <div className="mt-8 rounded-lg border border-zinc-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-zinc-900">Bundle QR Code</h2>
          <p className="mt-1 text-sm text-zinc-500">Scan to share this bundle with friends or at the checkout counter.</p>
          <div className="mt-4 flex items-start gap-6">
            <img src={bundle.qr_code_url} alt="Bundle QR code" className="h-36 w-36 rounded-lg border border-zinc-100" />
            <div className="text-sm text-zinc-600">
              <p className="font-medium text-zinc-800">{recipe.name}</p>
              <p className="mt-1">{bundle.servings} servings · ₹{bundle.total_price}</p>
              <a
                href={bundle.qr_code_url}
                download={`menukart-${recipe.slug}-${bundle.servings}.png`}
                className="mt-3 inline-block rounded-md border border-zinc-300 px-3 py-1.5 text-xs text-zinc-700 hover:border-brand hover:text-brand"
              >
                Download QR
              </a>
            </div>
          </div>
        </div>
      )}

      {/* Leftover suggestions */}
      {leftovers.length > 0 && (
        <div className="mt-8 rounded-lg border border-amber-200 bg-amber-50 p-6">
          <h2 className="text-lg font-semibold text-zinc-900">Use your leftovers!</h2>
          <p className="mt-1 text-sm text-zinc-600">
            Have ingredients left over from this meal? Try these recipes next.
          </p>
          <ul className="mt-4 space-y-2">
            {leftovers.map((s) => (
              <li key={s.slug} className="flex items-center justify-between rounded-lg bg-white/70 px-4 py-3">
                <div>
                  <Link href={`/recipes/${s.slug}`} className="font-medium text-zinc-800 hover:text-brand">
                    {s.name}
                  </Link>
                  <p className="text-xs text-zinc-500">{s.reason}</p>
                </div>
                <Link
                  href={`/recipes/${s.slug}`}
                  className="ml-4 shrink-0 rounded-md border border-amber-300 px-3 py-1.5 text-xs text-amber-700 hover:bg-amber-100"
                >
                  View recipe →
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
