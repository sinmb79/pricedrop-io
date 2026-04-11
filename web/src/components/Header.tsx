import Link from "next/link";

export default function Header() {
  return (
    <header className="sticky top-0 z-50 border-b border-gray-100 bg-white/80 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-5xl items-center justify-between px-4">
        <Link href="/" className="flex items-center gap-2">
          <span className="text-2xl">🏷️</span>
          <span className="text-xl font-bold tracking-tight text-gray-900">
            PriceDrop
          </span>
        </Link>
        <p className="hidden text-sm text-gray-500 sm:block">
          Korean deal tracker
        </p>
      </div>
    </header>
  );
}
