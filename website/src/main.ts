import "@fontsource/overpass/latin-400.css";
import "@fontsource/overpass/latin-600.css";
import "@fontsource/overpass-mono/latin-400.css";
import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { setupBench, type BenchData } from "./bench";
import { savedCaseHtml, stripSvg } from "./draw";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const bench = document.querySelector<HTMLElement>("#bench")!;
let benchReady = false;

function checkShape(data: StudyData): BenchData {
  const d = data as unknown as BenchData;
  if (!Array.isArray(d.cases) || d.cases.length !== 480 || !Array.isArray(d.settings) || d.settings.length !== 12 || !Array.isArray(d.triples) || d.triples.length !== 40) {
    throw new Error("unexpected data shape");
  }
  return d;
}

function render(data: StudyData): void {
  const d = checkShape(data);
  document.querySelector("#strip")!.innerHTML = stripSvg(d);
  document.querySelector("#saved-case")!.innerHTML = savedCaseHtml(d);
  if (!benchReady) {
    setupBench(d, data);
    benchReady = true;
  }
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    bench.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
