"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, Ingredient } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

type IngredientEntry =
  | { type: "catalog"; ingredient_id: string; name: string; quantity: string; unit: string; is_optional: boolean }
  | { type: "custom"; name: string; quantity: string; unit: string; is_optional: boolean };

const CUISINES = ["north-indian", "south-indian", "bengali", "gujarati", "maharashtrian", "punjabi", "snack", "sweet"];
const DIETS = ["veg", "vegan", "jain", "halal"];

export default function SubmitRecipePage() {
  const router = useRouter();
  const { user, loading: authLoading } = useAuth();

  const [name, setName] = useState("");
  const [cuisine, setCuisine] = useState("");
  const [originState, setOriginState] = useState("");
  const [description, setDescription] = useState("");
  const [servings, setServings] = useState(4);
  const [calories, setCalories] = useState(0);
  const [prepTime, setPrepTime] = useState(0);
  const [cookTime, setCookTime] = useState(0);
  const [dietaryTags, setDietaryTags] = useState<string[]>([]);
  const [ingredients, setIngredients] = useState<IngredientEntry[]>([]);

  const [catalog, setCatalog] = useState<Ingredient[]>([]);
  const [search, setSearch] = useState("");
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    api.get<Ingredient[]>("/api/v1/ingredients?limit=200").then(setCatalog).catch(() => {});
  }, []);

  useEffect(() => {
    if (!authLoading && !user) router.push("/login");
  }, [user, authLoading, router]);

  const handleVideoSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setVideoFile(file);
    setUploading(true);
    setError(null);
    try {
      const fd = new FormData();
      fd.append("file", file);
      const res = await api.upload<{ url: string }>("/api/v1/recipes/upload-video", fd);
      setVideoUrl(res.url);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Video upload failed");
      setVideoFile(null);
    } finally {
      setUploading(false);
    }
  };

  const filteredCatalog = catalog.filter(
    (i) => i.name.toLowerCase().includes(search.toLowerCase()) &&
      !ingredients.some((e) => e.type === "catalog" && e.ingredient_id === i.ingredient_id)
  );

  const addFromCatalog = (ing: Ingredient) => {
    setIngredients((prev) => [...prev, {
      type: "catalog", ingredient_id: ing.ingredient_id,
      name: ing.name, quantity: "100", unit: ing.unit, is_optional: false,
    }]);
    setSearch("");
  };

  const addCustom = () => {
    if (!search.trim()) return;
    setIngredients((prev) => [...prev, {
      type: "custom", name: search.trim(), quantity: "1", unit: "g", is_optional: false,
    }]);
    setSearch("");
  };

  const updateIngredient = (i: number, field: string, value: string | boolean) => {
    setIngredients((prev) => prev.map((e, idx) => idx === i ? { ...e, [field]: value } : e));
  };

  const removeIngredient = (i: number) => {
    setIngredients((prev) => prev.filter((_, idx) => idx !== i));
  };

  const toggleTag = (tag: string) => {
    setDietaryTags((prev) => prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!cuisine) { setError("Please select a cuisine."); return; }
    setSubmitting(true);
    setError(null);
    try {
      await api.post("/api/v1/recipes/submit", {
        name, cuisine, origin_state: originState || null, description: description || null,
        servings_base: servings, calories_per_serving: calories,
        prep_time_mins: prepTime, cook_time_mins: cookTime,
        dietary_tags: dietaryTags, video_url: videoUrl, ingredients,
      });
      setSuccess(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Submission failed");
    } finally {
      setSubmitting(false);
    }
  };

  if (authLoading) return <div className="mx-auto max-w-2xl px-6 py-10 text-zinc-500">Loading…</div>;

  if (success) return (
    <div className="mx-auto max-w-2xl px-6 py-20 text-center">
      <h2 className="text-2xl font-bold text-zinc-900">Recipe submitted!</h2>
      <p className="mt-3 text-zinc-500">It will be reviewed by our team and published once approved.</p>
      <button onClick={() => router.push("/recipes")} className="mt-6 rounded-md bg-brand px-6 py-2 text-white hover:opacity-90">
        Back to recipes
      </button>
    </div>
  );

  return (
    <div className="mx-auto max-w-2xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">Submit a Recipe</h1>
      <p className="mt-2 text-sm text-zinc-500">Your recipe will be reviewed before it goes live.</p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-6">
        <Field label="Recipe name *">
          <input required value={name} onChange={(e) => setName(e.target.value)}
            className={inputCls} placeholder="e.g. Aloo Palak" />
        </Field>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Cuisine *">
            <select required value={cuisine} onChange={(e) => setCuisine(e.target.value)} className={inputCls}>
              <option value="">Select cuisine</option>
              {CUISINES.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
          </Field>
          <Field label="Origin state">
            <input value={originState} onChange={(e) => setOriginState(e.target.value)}
              className={inputCls} placeholder="e.g. Punjab" />
          </Field>
        </div>

        <Field label="Description">
          <textarea value={description} onChange={(e) => setDescription(e.target.value)}
            rows={3} className={inputCls + " resize-none"} placeholder="Brief description of the dish" />
        </Field>

        <Field label="Recipe video">
          <label className="flex cursor-pointer items-center gap-3 rounded-md border border-dashed border-zinc-300 px-4 py-3 hover:border-brand">
            <input type="file" accept="video/*" className="hidden" onChange={handleVideoSelect} disabled={uploading} />
            <span className="text-sm text-zinc-500">
              {uploading ? "Uploading…" : videoFile ? `✓ ${videoFile.name}` : "Choose a video file (MP4, MOV, etc.)"}
            </span>
          </label>
          {videoFile && !uploading && !videoUrl && (
            <p className="mt-1 text-xs text-red-500">Upload failed — try again</p>
          )}
        </Field>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Servings (base)">
            <input type="number" min={1} max={20} value={servings} onChange={(e) => setServings(+e.target.value)} className={inputCls} />
          </Field>
          <Field label="Calories per serving">
            <input type="number" min={0} value={calories} onChange={(e) => setCalories(+e.target.value)} className={inputCls} />
          </Field>
          <Field label="Prep time (mins)">
            <input type="number" min={0} value={prepTime} onChange={(e) => setPrepTime(+e.target.value)} className={inputCls} />
          </Field>
          <Field label="Cook time (mins)">
            <input type="number" min={0} value={cookTime} onChange={(e) => setCookTime(+e.target.value)} className={inputCls} />
          </Field>
        </div>

        <Field label="Dietary tags">
          <div className="flex flex-wrap gap-2">
            {DIETS.map((d) => (
              <button type="button" key={d} onClick={() => toggleTag(d)}
                className={"rounded-full border px-3 py-1 text-sm transition " +
                  (dietaryTags.includes(d) ? "border-brand bg-brand text-white" : "border-zinc-300 text-zinc-700 hover:border-brand")}>
                {d}
              </button>
            ))}
          </div>
        </Field>

        <Field label="Ingredients">
          <div className="relative">
            <input value={search} onChange={(e) => setSearch(e.target.value)}
              className={inputCls} placeholder="Search catalog or type a new ingredient name…" />
            {search && (
              <div className="absolute z-10 mt-1 w-full rounded-md border border-zinc-200 bg-white shadow-lg">
                {filteredCatalog.slice(0, 6).map((ing) => (
                  <button key={ing.ingredient_id} type="button" onClick={() => addFromCatalog(ing)}
                    className="flex w-full items-center justify-between px-4 py-2 text-sm hover:bg-zinc-50">
                    <span>{ing.name}</span>
                    <span className="text-xs text-zinc-400">{ing.category} · {ing.unit}</span>
                  </button>
                ))}
                <button type="button" onClick={addCustom}
                  className="flex w-full items-center gap-2 border-t border-zinc-100 px-4 py-2 text-sm text-brand hover:bg-zinc-50">
                  <span>+ Add "{search}" as new ingredient</span>
                </button>
              </div>
            )}
          </div>

          {ingredients.length > 0 && (
            <ul className="mt-3 divide-y divide-zinc-100 rounded-md border border-zinc-200 bg-white">
              {ingredients.map((ing, i) => (
                <li key={i} className="flex items-center gap-2 px-3 py-2 text-sm">
                  <span className="w-40 truncate font-medium text-zinc-800">{ing.name}</span>
                  {ing.type === "custom" && (
                    <span className="rounded bg-amber-100 px-1.5 py-0.5 text-xs text-amber-700">new</span>
                  )}
                  <input value={ing.quantity} onChange={(e) => updateIngredient(i, "quantity", e.target.value)}
                    className="w-16 rounded border border-zinc-300 px-2 py-1 text-xs" placeholder="qty" />
                  <input value={ing.unit} onChange={(e) => updateIngredient(i, "unit", e.target.value)}
                    className="w-14 rounded border border-zinc-300 px-2 py-1 text-xs" placeholder="unit" />
                  <label className="ml-auto flex items-center gap-1 text-xs text-zinc-500">
                    <input type="checkbox" checked={ing.is_optional}
                      onChange={(e) => updateIngredient(i, "is_optional", e.target.checked)} />
                    optional
                  </label>
                  <button type="button" onClick={() => removeIngredient(i)}
                    className="ml-1 text-zinc-400 hover:text-red-500">✕</button>
                </li>
              ))}
            </ul>
          )}
        </Field>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button type="submit" disabled={submitting || uploading}
          className="w-full rounded-md bg-brand py-3 font-medium text-white hover:opacity-90 disabled:opacity-50">
          {uploading ? "Uploading video…" : submitting ? "Submitting…" : "Submit recipe for review"}
        </button>
      </form>
    </div>
  );
}

const inputCls = "w-full rounded-md border border-zinc-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand";

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-xs font-medium uppercase tracking-wide text-zinc-500">{label}</label>
      {children}
    </div>
  );
}
