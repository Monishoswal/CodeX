"""
Standardized Frontend Scaffolding Generator for Codex.
Emits complete, valid configuration files (tsconfig, postcss, tailwind, vite, package.json, entrypoints)
guaranteeing `npm run build` (`tsc && vite build`) executes cleanly.
Contains zero product-specific domain text or hardcoded blueprints.
"""

from typing import List

from engine.sandbox.workspace import ProjectSandbox

SCAFFOLD_FILES: List[str] = [
    "frontend/package.json",
    "frontend/tsconfig.json",
    "frontend/tsconfig.node.json",
    "frontend/tailwind.config.js",
    "frontend/postcss.config.js",
    "frontend/vite.config.ts",
    "frontend/index.html",
    "frontend/src/main.tsx",
    "frontend/src/index.css",
]

PACKAGE_JSON_TEMPLATE = """{
  "name": "codex-generated-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "lint": "eslint .",
    "preview": "vite preview"
  },
  "dependencies": {
    "clsx": "^2.1.1",
    "framer-motion": "^11.15.0",
    "lucide-react": "^0.468.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "tailwind-merge": "^2.5.5"
  },
  "devDependencies": {
    "@types/react": "^18.3.12",
    "@types/react-dom": "^18.3.1",
    "@vitejs/plugin-react": "^4.3.4",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.49",
    "tailwindcss": "^3.4.16",
    "typescript": "~5.6.2",
    "vite": "^5.4.11"
  }
}
"""

TSCONFIG_JSON_TEMPLATE = """{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": false,
    "noUnusedParameters": false,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
"""

TSCONFIG_NODE_JSON_TEMPLATE = """{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
"""

TAILWIND_CONFIG_TEMPLATE = """/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
"""

POSTCSS_CONFIG_TEMPLATE = """export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""

VITE_CONFIG_TEMPLATE = """import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
});
"""

INDEX_HTML_TEMPLATE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Application</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""

MAIN_TSX_TEMPLATE = """import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
"""

INDEX_CSS_TEMPLATE = """@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
"""


def emit_frontend_scaffold(sandbox: ProjectSandbox) -> List[str]:
    """Writes the standardized frontend build configurations and entrypoints into the sandbox."""
    sandbox.write_file("frontend/package.json", PACKAGE_JSON_TEMPLATE)
    sandbox.write_file("frontend/tsconfig.json", TSCONFIG_JSON_TEMPLATE)
    sandbox.write_file("frontend/tsconfig.node.json", TSCONFIG_NODE_JSON_TEMPLATE)
    sandbox.write_file("frontend/tailwind.config.js", TAILWIND_CONFIG_TEMPLATE)
    sandbox.write_file("frontend/postcss.config.js", POSTCSS_CONFIG_TEMPLATE)
    sandbox.write_file("frontend/vite.config.ts", VITE_CONFIG_TEMPLATE)
    sandbox.write_file("frontend/index.html", INDEX_HTML_TEMPLATE)
    sandbox.write_file("frontend/src/main.tsx", MAIN_TSX_TEMPLATE)
    sandbox.write_file("frontend/src/index.css", INDEX_CSS_TEMPLATE)
    return SCAFFOLD_FILES
