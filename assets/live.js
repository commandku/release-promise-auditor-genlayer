import { createClient } from "https://esm.sh/genlayer-js@2.2.1";
import { studioDevnet } from "https://esm.sh/genlayer-js@2.2.1/chains";

const CONTRACT = "0xFAa89c2cc2F2Da1c188A84bD0b14FA7abf83dFb4";
const chain = { ...studioDevnet, id: 61999, rpcUrls: { default: { http: ["https://studio.genlayer.com/api"] } } };
const client = createClient({ chain });
const status = document.getElementById("liveStatus");
const box = document.getElementById("audits");

function esc(s) { return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }

try {
  const raw = await client.readContract({ address: CONTRACT, functionName: "get_all_audits", args: [] });
  const audits = JSON.parse(String(raw));
  status.textContent = "Live read succeeded. " + audits.length + " audit(s) stored on chain at " + CONTRACT;
  box.innerHTML = audits.slice().reverse().map((a) => `
    <article class="audit">
      <strong>#${esc(a.id)} ${esc(a.project_name)}</strong>
      <div><span class="verdict v-${esc(a.verdict)}">${esc(a.verdict)}</span></div>
      <p><em>Promise:</em> ${esc(a.promise)}</p>
      <p><em>Validator reasoning:</em> ${esc(a.reasoning)}</p>
      <div class="quote">Promise page: "${esc(a.promise_quote)}"<br><a href="${esc(a.promise_url)}">${esc(a.promise_url)}</a></div>
      <div class="quote">Release page: "${esc(a.release_quote)}"<br><a href="${esc(a.release_url)}">${esc(a.release_url)}</a></div>
      <p>Submitter ${esc(a.submitter)}</p>
    </article>`).join("") || "<p>No audits yet.</p>";
} catch (error) {
  status.textContent = "Live read is warming up. Contract evidence is linked in the README.";
  box.innerHTML = "<pre>" + esc(error && error.message ? error.message : error) + "</pre>";
}
