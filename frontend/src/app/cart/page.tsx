"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useCart } from "@/context/CartContext";
import { useAuth } from "@/context/AuthContext";

declare global {
  interface Window { Razorpay: new (opts: object) => { open: () => void }; }
}

function loadRazorpayScript(): Promise<boolean> {
  return new Promise((resolve) => {
    if (document.getElementById("rzp-script")) { resolve(true); return; }
    const s = document.createElement("script");
    s.id = "rzp-script";
    s.src = "https://checkout.razorpay.com/v1/checkout.js";
    s.onload = () => resolve(true);
    s.onerror = () => resolve(false);
    document.body.appendChild(s);
  });
}

export default function CartPage() {
  const { items, removeItem, clear, total } = useCart();
  const { user } = useAuth();
  const router = useRouter();
  const [paying, setPaying] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCheckout = async () => {
    if (!user) { router.push("/login"); return; }
    setPaying(true);
    setError(null);
    try {
      const loaded = await loadRazorpayScript();
      if (!loaded) throw new Error("Could not load payment gateway. Check your connection.");

      const order = await api.post<{
        order_id: string; amount: number; currency: string; key_id: string;
      }>("/api/v1/orders/create", { amount: total });

      await new Promise<void>((resolve, reject) => {
        const rzp = new window.Razorpay({
          key: order.key_id,
          amount: order.amount,
          currency: order.currency,
          name: "MenuKart",
          description: `${items.length} recipe bundle${items.length > 1 ? "s" : ""}`,
          order_id: order.order_id,
          prefill: {
            name: user.name,
            email: user.email,
            contact: user.phone ?? "9999999999",
          },
          theme: { color: "#e05b1e" },
          handler: async (resp: {
            razorpay_order_id: string;
            razorpay_payment_id: string;
            razorpay_signature: string;
          }) => {
            try {
              await api.post("/api/v1/orders/verify", resp);
              // Persist order for delivery tracking page
              const stored = JSON.parse(localStorage.getItem("mk_orders") || "[]");
              stored.push({
                id: resp.razorpay_order_id,
                payment_id: resp.razorpay_payment_id,
                total,
                items: items.map((it) => ({
                  recipe_name: it.recipe_name,
                  servings: it.servings,
                  quantity: it.quantity,
                  unit_price: it.unit_price,
                })),
                placed_at: new Date().toISOString(),
                status: "paid",
              });
              localStorage.setItem("mk_orders", JSON.stringify(stored));
              clear();
              router.push("/order-success");
              resolve();
            } catch (e) {
              reject(e);
            }
          },
          modal: { ondismiss: () => reject(new Error("cancelled")) },
        });
        rzp.open();
      });
    } catch (e) {
      if (e instanceof Error && e.message !== "cancelled") {
        setError(e.message);
      }
    } finally {
      setPaying(false);
    }
  };

  if (items.length === 0) {
    return (
      <div className="mx-auto max-w-3xl px-6 py-20 text-center">
        <h1 className="text-2xl font-semibold text-zinc-800">Your cart is empty</h1>
        <Link href="/recipes" className="mt-6 inline-block text-brand hover:underline">
          Browse recipes →
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">Cart</h1>
      <ul className="mt-8 divide-y divide-zinc-200 rounded-lg border border-zinc-200 bg-white">
        {items.map((it) => (
          <li key={it.bundle_id} className="flex items-center justify-between p-4">
            <div>
              <p className="font-semibold text-zinc-900">{it.recipe_name}</p>
              <p className="text-sm text-zinc-600">{it.servings} servings × {it.quantity}</p>
            </div>
            <div className="flex items-center gap-4">
              <span className="font-mono text-zinc-800">₹{(it.unit_price * it.quantity).toFixed(2)}</span>
              <button onClick={() => removeItem(it.bundle_id)} className="text-sm text-red-600 hover:underline">
                Remove
              </button>
            </div>
          </li>
        ))}
      </ul>

      <div className="mt-8 flex items-center justify-between">
        <button onClick={clear} className="text-sm text-zinc-500 hover:text-red-600">Clear cart</button>
        <div className="text-right">
          <p className="text-sm text-zinc-600">Subtotal</p>
          <p className="text-3xl font-bold text-brand">₹{total.toFixed(2)}</p>
        </div>
      </div>

      {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

      <button
        onClick={handleCheckout}
        disabled={paying}
        className="mt-6 w-full rounded-md bg-brand px-6 py-3 text-white shadow-sm hover:opacity-90 disabled:opacity-50"
      >
        {paying ? "Opening payment…" : `Pay ₹${total.toFixed(2)}`}
      </button>

      {!user && (
        <p className="mt-3 text-center text-sm text-zinc-500">
          <Link href="/login" className="text-brand hover:underline">Log in</Link> to checkout
        </p>
      )}
    </div>
  );
}
