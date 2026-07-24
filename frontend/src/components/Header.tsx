"use client";

import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import { useCart } from "@/context/CartContext";

export function Header() {
  const { user, loading, logout } = useAuth();
  const { count } = useCart();

  return (
    <header className="border-b border-zinc-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link href="/" className="text-2xl font-bold text-brand">
          MenuKart
        </Link>
        <nav className="flex items-center gap-5 text-sm">
          <Link href="/recipes" className="hover:text-brand">Recipes</Link>
          <Link href="/health-packs" className="hover:text-brand">Health Packs</Link>
          <Link href="/subscriptions" className="hover:text-brand">Subscribe</Link>
          <Link href="/cooks" className="hover:text-brand">Cooks</Link>
          <Link href="/cart" className="relative hover:text-brand">
            Cart{count > 0 && <span className="ml-1 rounded-full bg-brand px-2 py-0.5 text-xs text-white">{count}</span>}
          </Link>
          {loading ? null : user ? (
            <>
              <Link href="/orders" className="hover:text-brand">My Orders</Link>
              <Link href="/recipes/submit" className="hover:text-brand">Submit Recipe</Link>
              {user.role === "admin" && (
                <Link href="/admin/recipes" className="hover:text-brand">Admin</Link>
              )}
              <span className="text-zinc-500">Hi, {user.name.split(" ")[0]}</span>
              <button onClick={logout} className="hover:text-brand">Logout</button>
            </>
          ) : (
            <>
              <Link href="/login" className="hover:text-brand">Login</Link>
              <Link href="/signup" className="rounded-md bg-brand px-3 py-1.5 text-white hover:opacity-90">Sign up</Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
