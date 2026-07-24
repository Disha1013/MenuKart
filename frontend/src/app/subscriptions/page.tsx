"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

declare global {
  interface Window { Razorpay: new (opts: object) => { open: () => void }; }
}

interface Plan {
  plan_type: string;
  name: string;
  duration_days: number;
  meals_per_week: number;
  price: number;
  description: string;
  features: string[];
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

export default function SubscriptionsPage() {
  const { user } = useAuth();
  const router = useRouter();
  const [plans, setPlans] = useState<Plan[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [paying, setPaying] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    api.get<Plan[]>("/api/v1/subscriptions/plans").then(setPlans).catch(() => {});
  }, []);

  const handleSubscribe = async (planType: string, price: number, planName: string) => {
    if (!user) { router.push("/login"); return; }
    setPaying(true);
    setError(null);
    setSelected(planType);
    try {
      const loaded = await loadRazorpayScript();
      if (!loaded) throw new Error("Could not load payment gateway.");

      const order = await api.post<{
        order_id: string; amount: number; currency: string; key_id: string;
      }>("/api/v1/orders/create", { amount: price });

      await new Promise<void>((resolve, reject) => {
        const rzp = new window.Razorpay({
          key: order.key_id,
          amount: order.amount,
          currency: order.currency,
          name: "MenuKart",
          description: planName,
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
              await api.post("/api/v1/subscriptions/subscribe", {
                plan_type: planType,
                razorpay_payment_id: resp.razorpay_payment_id,
              });
              setSuccess(`🎉 You're subscribed to the ${planName}! Your first delivery will be scheduled within 24 hours.`);
              resolve();
            } catch (e) { reject(e); }
          },
          modal: { ondismiss: () => reject(new Error("cancelled")) },
        });
        rzp.open();
      });
    } catch (e) {
      if (e instanceof Error && e.message !== "cancelled") setError(e.message);
    } finally {
      setPaying(false);
      setSelected(null);
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-bold text-zinc-900">Weekly Meal Plan Subscriptions</h1>
        <p className="mt-2 text-zinc-500">
          Fresh, pre-portioned ingredient bundles delivered to your door. No planning needed.
        </p>
      </div>

      {success && (
        <div className="mb-6 rounded-lg border border-green-300 bg-green-50 p-4 text-center text-green-800">
          {success}
        </div>
      )}
      {error && <p className="mb-4 text-center text-sm text-red-600">{error}</p>}

      <div className="grid gap-6 sm:grid-cols-2">
        {plans.map((plan) => {
          const isMonthly = plan.plan_type === "monthly";
          return (
            <div
              key={plan.plan_type}
              className={`relative rounded-2xl border-2 p-6 ${isMonthly ? "border-brand bg-brand/5" : "border-zinc-200 bg-white"}`}
            >
              {isMonthly && (
                <span className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-brand px-4 py-0.5 text-xs font-semibold text-white">
                  Best Value
                </span>
              )}
              <h2 className="text-xl font-bold text-zinc-900">{plan.name}</h2>
              <div className="mt-2 flex items-baseline gap-1">
                <span className="text-4xl font-extrabold text-brand">₹{plan.price.toFixed(0)}</span>
                <span className="text-sm text-zinc-500">/{plan.duration_days === 7 ? "week" : "month"}</span>
              </div>
              <p className="mt-3 text-sm text-zinc-600">{plan.description}</p>

              <ul className="mt-4 space-y-2">
                {plan.features.map((f) => (
                  <li key={f} className="flex items-start gap-2 text-sm text-zinc-700">
                    <span className="mt-0.5 text-green-500">✓</span>
                    {f}
                  </li>
                ))}
              </ul>

              <button
                onClick={() => handleSubscribe(plan.plan_type, plan.price, plan.name)}
                disabled={paying && selected === plan.plan_type}
                className={`mt-6 w-full rounded-lg py-3 font-semibold transition ${
                  isMonthly
                    ? "bg-brand text-white hover:opacity-90"
                    : "border border-brand text-brand hover:bg-brand hover:text-white"
                } disabled:opacity-50`}
              >
                {paying && selected === plan.plan_type ? "Opening payment…" : `Subscribe — ₹${plan.price.toFixed(0)}`}
              </button>
            </div>
          );
        })}
      </div>

      <div className="mt-10 rounded-xl border border-zinc-200 bg-zinc-50 p-6">
        <h3 className="font-semibold text-zinc-800">How it works</h3>
        <div className="mt-4 grid gap-4 sm:grid-cols-3 text-sm text-zinc-600">
          <div className="flex gap-3">
            <span className="text-xl">📋</span>
            <div>
              <p className="font-medium text-zinc-800">1. Choose your plan</p>
              <p>Pick weekly or monthly based on your needs and budget.</p>
            </div>
          </div>
          <div className="flex gap-3">
            <span className="text-xl">📦</span>
            <div>
              <p className="font-medium text-zinc-800">2. We curate recipes</p>
              <p>Our chefs select seasonal, balanced meals matched to your preferences.</p>
            </div>
          </div>
          <div className="flex gap-3">
            <span className="text-xl">🚚</span>
            <div>
              <p className="font-medium text-zinc-800">3. Fresh delivery</p>
              <p>Pre-portioned ingredients arrive at your door, ready to cook.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
