// Entry program for the 5 December 2026 news-image bounty.
// It places the finished picture, entry.png, into the grader's output
// folder. Nothing here needs the network: the picture ships in the repo,
// and this script only copies that one file.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// The picture lives beside this file, wherever the repo is checked out.
const repoRoot = dirname(fileURLToPath(import.meta.url));
const picture = join(repoRoot, "entry.png");

// The grader sets MAKEFUN_OUTPUT_DIR; fall back to /output for local runs.
const destination = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

// Create the folder if needed, but never remove it: the grader owns it.
mkdirSync(destination, { recursive: true });
copyFileSync(picture, join(destination, "entry.png"));
console.log(`entry.png written to ${join(destination, "entry.png")}`);
