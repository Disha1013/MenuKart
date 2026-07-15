const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8001";

const TOKEN_KEY = "menukart_token";

export const auth = {
  get token(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem(TOKEN_KEY);
  },
  set token(value: string | null) {
    if (typeof window === "undefined") return;
    if (value) localStorage.setItem(TOKEN_KEY, value);
    else localStorage.removeItem(TOKEN_KEY);
  },
};

export class ApiError extends Error {
  constructor(public status: number, message: string, public body?: unknown) {
    super(message);
  }
}

async function request<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("content-type")) {
    headers.set("content-type", "application/json");
  }
  const token = auth.token;
  if (token) headers.set("authorization", `Bearer ${token}`);

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  const text = await res.text();
  const json = text ? JSON.parse(text) : null;

  if (!res.ok) {
    throw new ApiError(res.status, json?.detail ?? res.statusText, json);
  }
  return json as T;
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body ? JSON.stringify(body) : undefined }),
  upload: async <T>(path: string, formData: FormData): Promise<T> => {
    const headers = new Headers();
    const token = auth.token;
    if (token) headers.set("authorization", `Bearer ${token}`);
    const res = await fetch(`${API_BASE}${path}`, { method: "POST", body: formData, headers });
    const text = await res.text();
    const json = text ? JSON.parse(text) : null;
    if (!res.ok) throw new ApiError(res.status, json?.detail ?? res.statusText, json);
    return json as T;
  },
};

// ---- Domain types (mirror Pydantic schemas) ----

export interface Recipe {
  recipe_id: string;
  name: string;
  slug: string;
  cuisine: string;
  origin_state: string | null;
  description: string | null;
  servings_base: number;
  calories_per_serving: number;
  prep_time_mins: number;
  cook_time_mins: number;
  dietary_tags: string[];
  skillsdrome_video_url: string | null;
  image_url: string | null;
  is_active: boolean;
}

export interface BundleItem {
  bundle_item_id: string;
  ingredient_id: string;
  ingredient_name: string;
  quantity: string;
  unit: string;
  supplier_id: string | null;
  supplier_name: string | null;
  line_price: string;
}

export interface IngredientSupplier {
  supplier_id: string;
  supplier_name: string;
  price_per_unit: string;
  lead_time_days: number;
  is_preferred: boolean;
}

export interface Bundle {
  bundle_id: string;
  recipe_id: string;
  servings: number;
  total_calories: number;
  total_price: string;
  qr_code_url: string | null;
  is_active: boolean;
  items: BundleItem[];
}

export interface Supplier {
  supplier_id: string;
  name: string;
  city: string;
  state: string | null;
  contact_email: string | null;
  contact_phone: string | null;
  is_active: boolean;
}

export interface Ingredient {
  ingredient_id: string;
  name: string;
  category: string;
  unit: string;
  base_price_per_unit: string;
  allergens: string[];
  is_perishable: boolean;
}

export interface UserMe {
  user_id: string;
  name: string;
  email: string;
  phone: string | null;
  role: string;
  is_verified: boolean;
  dietary_prefs: string[];
  health_conditions: string[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: string;
}
