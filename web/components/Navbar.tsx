import Link from "next/link";

const LINKS = [
  { name: "Home", href: "/" },
  { name: "Profile", href: "/profile" },
  { name: "Repositories", href: "/repositories" },
  { name: "Compare", href: "/compare" },
  { name: "Improve", href: "/improve" },
];

export default function Navbar() {
  return (
    <header className="sticky top-0 z-40 border-b border-zinc-800 bg-[#0A0A0F]/95 backdrop-blur">
      <nav className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
        <Link href="/" className="flex items-center gap-2 font-grotesk text-lg font-bold">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/logo.png" alt="GitHub Analyzer logo" className="h-8 w-auto" />
          GitHub Analyzer
        </Link>
        <div className="flex gap-5 text-sm text-zinc-400">
          {LINKS.map((l) => (
            <Link key={l.href} href={l.href} className="transition-colors hover:text-amber-400">
              {l.name}
            </Link>
          ))}
        </div>
      </nav>
    </header>
  );
}
