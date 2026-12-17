#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
out=${1:-/workspace/Yaya-Reader.html}
tmp=$(mktemp -d)
ln -s "${MODULES:-$PWD/frontend/node_modules}" "$tmp/node_modules"
cp frontend/src/pages/Yaya.tsx "$tmp/"
cp frontend/src/index.css "$tmp/"
(
cd "$tmp"
cat > main.tsx <<'JS'
import {createRoot} from 'react-dom/client'
import Yaya from './Yaya'
createRoot(document.getElementById('root')!).render(<Yaya />)
JS
node_modules/.bin/esbuild main.tsx --bundle --jsx=automatic --minify --outfile=app.js
node_modules/.bin/tailwindcss -i index.css --content './*.tsx' -o app.css --minify
)
{
echo '<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;; script-src &#39;unsafe-inline&#39;; style-src &#39;unsafe-inline&#39;"><title>48Portal · Yaya</title><style>'
cat "$tmp/app.css"
echo '</style><body style="background:#030712;color:white;padding:3vw"><main id="root" style="max-width:960px;margin:auto"></main><script>'
cat "$tmp/app.js"
echo '</script></body></html>'
} > "$out"
