"use client";

import { useEffect, useRef } from "react";

const KEY = "everything-ai-theme";
const OPTIONS = [
  ["light", "Light"],
  ["dark", "Dark"],
  ["system", "System"],
] as const;

type ThemeChoice = (typeof OPTIONS)[number][0];

function readChoice(): ThemeChoice {
  const stored = window.localStorage.getItem(KEY);
  return stored === "light" || stored === "dark" || stored === "system" ? stored : "system";
}

function applyTheme(choice: ThemeChoice) {
  const dark = choice === "dark" || (choice === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.classList.toggle("dark", dark);
  document.documentElement.classList.toggle("light", !dark);
  document.documentElement.dataset.theme = choice;
}

export function ThemeSwitcher() {
  const selectRef = useRef<HTMLSelectElement>(null);

  useEffect(() => {
    const next = readChoice();
    if (selectRef.current) selectRef.current.value = next;
    applyTheme(next);
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const onChange = () => {
      if (readChoice() === "system") applyTheme("system");
    };
    media.addEventListener("change", onChange);
    return () => media.removeEventListener("change", onChange);
  }, []);

  return (
    <label className="theme-switcher">
      <span className="sr-only">Theme</span>
      <select
        ref={selectRef}
        aria-label="Theme"
        defaultValue="system"
        suppressHydrationWarning
        onChange={(event) => {
          const next = event.target.value as ThemeChoice;
          window.localStorage.setItem(KEY, next);
          applyTheme(next);
        }}
      >
        {OPTIONS.map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
      </select>
    </label>
  );
}
