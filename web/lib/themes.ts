import type { Locale, ThemeName } from "@/lib/types";

export const DEFAULT_THEME: ThemeName = "signal";
export const THEME_STORAGE_KEY = "pulse-theme";

type ThemeOption = {
  value: ThemeName;
  dotClassName: string;
  label: Record<Locale, string>;
};

export const THEME_OPTIONS: ThemeOption[] = [
  {
    value: "signal",
    dotClassName: "theme-dot signal",
    label: {
      zh: "信号金",
      en: "Signal"
    }
  },
  {
    value: "ocean",
    dotClassName: "theme-dot ocean",
    label: {
      zh: "深海蓝",
      en: "Ocean"
    }
  },
  {
    value: "forest",
    dotClassName: "theme-dot forest",
    label: {
      zh: "松林绿",
      en: "Forest"
    }
  },
  {
    value: "ember",
    dotClassName: "theme-dot ember",
    label: {
      zh: "余烬红",
      en: "Ember"
    }
  }
];

export function isThemeName(value: string): value is ThemeName {
  return THEME_OPTIONS.some((option) => option.value === value);
}

function getThemeStorage(): Storage | null {
  if (typeof window === "undefined") {
    return null;
  }
  try {
    const storage = window.localStorage;
    if (
      storage &&
      typeof storage.getItem === "function" &&
      typeof storage.setItem === "function"
    ) {
      return storage;
    }
  } catch {
    return null;
  }
  return null;
}

export function readStoredTheme(): ThemeName | null {
  const storage = getThemeStorage();
  if (!storage) {
    return null;
  }
  const value = storage.getItem(THEME_STORAGE_KEY);
  return value && isThemeName(value) ? value : null;
}

export function writeStoredTheme(theme: ThemeName): void {
  const storage = getThemeStorage();
  if (!storage) {
    return;
  }
  storage.setItem(THEME_STORAGE_KEY, theme);
}
