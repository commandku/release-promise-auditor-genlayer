const $ = (id) => document.getElementById(id);
$("prepare").addEventListener("click", () => {
  const payload = {
    function: "audit_release",
    args: [$("project").value.trim(), $("promise").value.trim(), $("promiseUrl").value.trim(), $("releaseUrl").value.trim()]
  };
  $("payload").textContent = JSON.stringify(payload, null, 2) +
    "\n\nPaste these args into audit_release in GenLayer Studio. Validators will fetch both pages and judge.";
});
