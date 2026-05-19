import Link from "next/link";

export default function Home() {
  return (
    <div className="mx-auto max-w-4xl px-6 py-16">
      <h1 className="text-5xl font-bold tracking-tight text-zinc-900">
        Buy by <span className="text-brand">dish</span>, not by ingredient.
      </h1>
      <p className="mt-6 text-lg text-zinc-600">
        Pick a recipe, choose your serving size, and we&apos;ll deliver every ingredient
        pre-measured for exactly that meal. No waste. No 45 minutes of meal planning.
      </p>
      <div className="mt-10 flex flex-wrap gap-4">
        <Link
          href="/recipes"
          className="rounded-md bg-brand px-6 py-3 text-white shadow-sm hover:opacity-90"
        >
          Browse recipes
        </Link>
        <Link
          href="/signup"
          className="rounded-md border border-zinc-300 bg-white px-6 py-3 text-zinc-800 hover:border-brand hover:text-brand"
        >
          Create account
        </Link>
      </div>

      <section className="mt-16 grid gap-8 sm:grid-cols-3">
        <Feature title="50+ recipe library" body="From Chicken Biryani to Dhokla — exact ingredient quantities." />
        <Feature title="Dietician-verified" body="Health-condition packs for diabetes, kidney, obesity, pregnancy." />
        <Feature title="Weekly subscriptions" body="7 meal kits delivered every Monday." />
      </section>
    </div>
  );
}

function Feature({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-lg border border-zinc-200 bg-white p-6">
      <h3 className="text-lg font-semibold text-zinc-900">{title}</h3>
      <p className="mt-2 text-sm text-zinc-600">{body}</p>
    </div>
  );
}
