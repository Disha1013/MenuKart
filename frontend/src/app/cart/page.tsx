"use client";

import Link from "next/link";
import { useCart } from "@/context/CartContext";

export default function CartPage() {
  const { items, removeItem, clear, total } = useCart();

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
      <button className="mt-8 w-full rounded-md bg-brand px-6 py-3 text-white shadow-sm hover:opacity-90">
        Checkout (Phase 4)
      </button>
    </div>
  );
}
