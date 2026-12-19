# Studix – General Study App

This package is based on the original standalone HTML frontend you supplied. It preserves its existing pages and API request logic, changes the main navigation and dashboard shortcut icons to Lucide icons, updates some copy, and disables the DSA-specific sorting/searching simulator so the Visuals area focuses on general concept visualization.

## Install in your existing Vite project
1. In VS Code, open your existing `Studix2_Frontend` folder.
2. Make a backup copy of its current root `index.html` (for example, `index.backup.html`).
3. Extract this ZIP.
4. Copy the included `index.html` into the root of `Studix2_Frontend`, replacing the existing root `index.html`. Do not replace or delete `src`, `package.json`, `.env`, or `node_modules`.
5. Open the VS Code terminal in `Studix2_Frontend` (the folder containing `package.json`).
6. Run `npm run dev`.
7. Open the localhost URL printed by Vite, usually `http://localhost:5173`.

## Important
- This is your original standalone HTML app served by Vite. It does not use `src/App.jsx`.
- Your existing API endpoint and request logic from the supplied HTML are retained. Backend-dependent login and AI features need the configured backend to be online.
- Lucide icons load from a CDN and therefore need an internet connection.
- The UI has not been fully browser-tested with your backend.
