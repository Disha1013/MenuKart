"use client";

import Link from "next/link";

export default function OrderSuccessPage() {
  return (
    <div className="mx-auto max-w-xl px-6 py-24 text-center">
      <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-green-100">
        <svg className="h-8 w-8 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
        </svg>
      </div>
      <h1 className="mt-6 text-3xl font-bold text-zinc-900">Order placed!</h1>
      <p className="mt-3 text-zinc-500">
        Your payment was successful. Your ingredient bundles will be packed and delivered soon.
      </p>
      <div className="mt-8 flex flex-wrap justify-center gap-4">
        <Link
          href="/orders"
          className="rounded-md bg-brand px-6 py-3 text-white hover:opacity-90"
        >
          Track your order →
        </Link>
        <Link
          href="/recipes"
          className="rounded-md border border-zinc-300 px-6 py-3 text-zinc-700 hover:border-zinc-400"
        >
          Browse more recipes
        </Link>
      </div>
    </div>
  );
}
