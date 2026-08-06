import { Menu, Search, Sun, Moon, Download } from "lucide-react";
import { Button } from "../ui/Button";
import { Badge } from "../ui/Badge";
import { GithubMark, MODEL_VERSION } from "../../lib/constants";

export function Header({ onMenu, theme, onToggleTheme, onExport }) {
  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b border-slate-200 bg-white/80 px-4 backdrop-blur-md dark:border-slate-800 dark:bg-slate-900/80 lg:px-6">
      <button
        onClick={onMenu}
        className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 lg:hidden dark:hover:bg-slate-800"
      >
        <Menu className="h-5 w-5" />
      </button>

      {/* Search */}
      <div className="relative hidden max-w-sm flex-1 sm:block">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
        <input
          placeholder="Search players, features, metrics…"
          className="h-9 w-full rounded-lg border border-slate-200 bg-slate-50 pl-9 pr-3 text-sm text-slate-700 placeholder:text-slate-400 focus:border-blue-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-500/20 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:focus:bg-slate-900"
        />
      </div>

      <div className="ml-auto flex items-center gap-2">
        <Badge tone="success" className="hidden md:inline-flex">
          <span className="h-1.5 w-1.5 rounded-full bg-green-500" />
          {MODEL_VERSION}
        </Badge>

        <Button variant="ghost" size="icon" onClick={onToggleTheme} aria-label="Toggle theme">
          {theme === "dark" ? <Sun className="h-[18px] w-[18px]" /> : <Moon className="h-[18px] w-[18px]" />}
        </Button>

        <Button variant="outline" size="sm" onClick={onExport} className="hidden sm:inline-flex">
          <Download className="h-4 w-4" />
          Export
        </Button>

        <a
          href="https://github.com"
          target="_blank"
          rel="noreferrer"
          className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-slate-600 transition-colors hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
          aria-label="GitHub"
        >
          <GithubMark className="h-[18px] w-[18px]" />
        </a>
      </div>
    </header>
  );
}
