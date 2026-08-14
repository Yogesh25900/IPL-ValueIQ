import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Sidebar } from "./components/layout/Sidebar";
import { Header } from "./components/layout/Header";
import { useTheme } from "./hooks/useTheme";
import Dashboard from "./pages/Dashboard";
import Predict from "./pages/Predict";
import Insights from "./pages/Insights";
import Fairness from "./pages/Fairness";
import Exploratory from "./pages/Exploratory";
import Methodology from "./pages/Methodology";
import About from "./pages/About";

const PAGES = {
  dashboard: Dashboard,
  predict: Predict,
  insights: Insights,
  fairness: Fairness,
  eda: Exploratory,
  methodology: Methodology,
  about: About,
};

export default function App() {
  const { theme, toggle } = useTheme();
  const [page, setPage] = useState("dashboard");
  const [mobileOpen, setMobileOpen] = useState(false);
  const Active = PAGES[page];

  const navigate = (key) => {
    setPage(key);
    setMobileOpen(false);
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#0b1120]">
      <Sidebar
        active={page}
        onNavigate={navigate}
        mobileOpen={mobileOpen}
        onClose={() => setMobileOpen(false)}
      />

      <div className="lg:pl-64">
        <Header
          onMenu={() => setMobileOpen(true)}
          theme={theme}
          onToggleTheme={toggle}
          onExport={() => window.print()}
        />

        <main className="mx-auto max-w-7xl px-4 py-6 lg:px-8 lg:py-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={page}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
            >
              <Active onNavigate={navigate} />
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}
