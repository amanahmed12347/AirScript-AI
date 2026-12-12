import { createContext, useContext } from "react";

export type Theme = "dark" | "light";
export const ThemeContext = createContext({
  theme: "dark" as Theme,
  setTheme: (_theme: Theme) => {
    void _theme;
  },
});
export const useTheme = () => useContext(ThemeContext);
