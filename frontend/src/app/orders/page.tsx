"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/context/AuthContext";

interface StoredOrder {
  id: string;
  payment_id: string;
  total: number;
  items: { recipe_name: string; servings: number; quantity: number; unit_price: number }[];
  placed_at: string;
  status: string;
}

const STATUS_STEPS = [
  { key: "paid",      label: "Order Placed",    icon: "✅" },
  { key: "packed",    label: "Packing",          icon: "📦" },
  { key: "shipped",   label: "Out for Delivery", icon: "🚚" },
  { key: "delivered", label: "Delivered",        icon: "🏠" },
];

function getStepIndex(status: string): number {
  const idx = STATUS_STEPS.findIndex((s) => s.key === status);
  return idx === -1 ? 0 : idx;
}

function mockProgressStatus(placedAt: string): string {
  const diffSec = (Date.now() - new Date(placedAt).getTime()) / 1000;
  if (diffSec < 30) return "paid";     // first 30 s → Order placed
  if (diffSec < 90) return "packed";   // 30 s – 1.5 min → Packing
  if (diffSec < 180) return "shipped"; // 1.5 – 3 min → Out for delivery
  return "delivered";                  // 3 min+ → Delivered
}

export default function OrdersPage() {
  const { user, loading: authLoading } = useAuth();
  const [orders, setOrders] = useState<StoredOrder[]>([]);

  const loadOrders = () => {
    const raw = localStorage.getItem("mk_orders");
    if (raw) {
      try {
        const parsed: StoredOrder[] = JSON.parse(raw);
        setOrders([...parsed].reverse());
      } catch { /* noop */ }
    }
  };

  useEffect(() => {
    loadOrders();
    const interval = setInterval(loadOrders, 15000); // re-render every 15 s
    return () => clearInterval(interval);
  }, []);

  if (authLoading) return null;

  if (!user) {
    return (
      <div className="mx-auto max-w-xl px-6 py-20 text-center">
        <h1 className="text-2xl font-semibold text-zinc-800">Sign in to view your orders</h1>
        <Link href="/login" className="mt-4 inline-block text-brand hover:underline">Login →</Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="text-3xl font-bold text-zinc-900">My Orders</h1>

      {orders.length === 0 && (
        <div className="mt-10 rounded-xl border border-zinc-200 bg-zinc-50 py-16 text-center">
          <p className="text-zinc-500">You haven't placed any orders yet.</p>
          <Link href="/recipes" className="mt-3 inline-block text-brand hover:underline">
            Browse recipes →
          </Link>
        </div>
      )}

      <div className="mt-6 space-y-6">
        {orders.map((order) => {
          const mockStatus = mockProgressStatus(order.placed_at);
          const stepIdx = getStepIndex(mockStatus);

          return (
            <div key={order.id} className="rounded-xl border border-zinc-200 bg-white p-6">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-xs text-zinc-400">
                    Order ID: <span className="font-mono">{order.id.slice(0, 12)}…</span>
                  </p>
                  <p className="text-xs text-zinc-400">
                    Placed: {new Date(order.placed_at).toLocaleString("en-IN", {
                      day: "numeric", month: "short", year: "numeric",
                      hour: "2-digit", minute: "2-digit",
                    })}
                  </p>
                </div>
                <span className="text-xl font-bold text-brand">₹{order.total.toFixed(2)}</span>
              </div>

              {/* Delivery tracker */}
              <div className="mt-5">
                <div className="relative flex items-center justify-between">
                  <div className="absolute left-0 right-0 top-1/2 -translate-y-1/2 h-1 bg-zinc-200 rounded" />
                  <div
                    className="absolute left-0 top-1/2 -translate-y-1/2 h-1 bg-brand rounded transition-all duration-500"
                    style={{ width: `${(stepIdx / (STATUS_STEPS.length - 1)) * 100}%` }}
                  />
                  {STATUS_STEPS.map((step, i) => (
                    <div key={step.key} className="relative flex flex-col items-center">
                      <div
                        className={`z-10 flex h-9 w-9 items-center justify-center rounded-full border-2 text-sm transition ${
                          i <= stepIdx
                            ? "border-brand bg-brand text-white"
                            : "border-zinc-300 bg-white text-zinc-400"
                        }`}
                      >
                        {step.icon}
                      </div>
                      <p
                        className={`mt-1.5 text-center text-xs ${
                          i <= stepIdx ? "font-semibold text-brand" : "text-zinc-400"
                        }`}
                      >
                        {step.label}
                      </p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Items */}
              <ul className="mt-5 divide-y divide-zinc-100">
                {order.items.map((it, i) => (
                  <li key={i} className="flex items-center justify-between py-2 text-sm">
                    <div>
                      <span className="font-medium text-zinc-800">{it.recipe_name}</span>
                      <span className="ml-2 text-zinc-400">{it.servings} servings × {it.quantity}</span>
                    </div>
                    <span className="font-mono text-zinc-700">₹{(it.unit_price * it.quantity).toFixed(2)}</span>
                  </li>
                ))}
              </ul>

              {mockStatus === "delivered" && (
                <p className="mt-4 rounded-md bg-green-50 px-3 py-2 text-sm text-green-700">
                  Delivered! Enjoy your meal. Leave a review to help other food lovers.
                </p>
              )}
              {mockStatus === "shipped" && (
                <p className="mt-4 rounded-md bg-blue-50 px-3 py-2 text-sm text-blue-700">
                  Your order is on its way. Expected delivery within 2–4 hours.
                </p>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
