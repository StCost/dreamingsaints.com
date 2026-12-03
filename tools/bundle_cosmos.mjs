// The home page sky: cosmos.js plus the parts of three.js it uses, in one small self-hosted file.
//   cd tools && npm install && node bundle_cosmos.mjs        -> ../cosmos.min.js
// three.js is pinned in tools/package.json. Edit cosmos.js, then run this again.
import { build } from "esbuild";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
await build({
  entryPoints: [path.join(here, "..", "cosmos.js")],
  outfile: path.join(here, "..", "cosmos.min.js"),
  bundle: true,
  format: "esm",
  minify: true,
  target: "es2020",
  legalComments: "eof",
  nodePaths: [path.join(here, "node_modules")],
  logLevel: "info",
});
