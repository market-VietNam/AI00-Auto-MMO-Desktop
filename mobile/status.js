// Read-only local import; never fetches, uploads, sends commands or stores snapshots.
(function (root) {
  "use strict";
  const shops = ["fixture-a", "fixture-b"];
  const states = ["idle", "running", "stopping", "review", "completed", "failed"];
  function parseStatus(raw) {
    if (typeof raw !== "string" || raw.length > 16384) throw new Error("Invalid snapshot");
    const s = JSON.parse(raw);
    if (!s || s.schema_version !== 1 || s.mode !== "offline_fixture" ||
        !shops.includes(s.workspace) || !states.includes(s.state) ||
        typeof s.updated_at !== "string" || !/^\d{4}-\d{2}-\d{2}T/.test(s.updated_at) ||
        !Number.isFinite(Date.parse(s.updated_at)) ||
        s.live_api !== false || s.paid !== false || s.external_action_allowed !== false)
      throw new Error("Invalid or unsafe snapshot");
    if (s.result !== null && (s.state !== "completed" ||
        typeof s.result?.cache_reuse !== "boolean" ||
        !Number.isSafeInteger(s.result?.video_bytes) || s.result.video_bytes <= 0))
      throw new Error("Invalid result");
    if (s.state === "completed" && s.result === null) throw new Error("Missing result");
    return {workspace:s.workspace, state:s.state, updated_at:s.updated_at,
      result:s.result === null ? null : {cache_reuse:s.result.cache_reuse, video_bytes:s.result.video_bytes}};
  }
  if (typeof module !== "undefined") module.exports = {parseStatus};
  if (root.document) {
    const input = root.document.getElementById("status-file");
    const output = root.document.getElementById("snapshot");
    const clear = root.document.getElementById("clear-status");
    let generation = 0;
    input.addEventListener("change", async () => {
      const current = ++generation;
      output.textContent = "No snapshot loaded.";
      try {
        const file = input.files[0];
        if (!file || file.size > 16384) throw new Error("Invalid file");
        const snapshot = parseStatus(await file.text());
        if (current === generation)
          output.textContent = JSON.stringify(snapshot, null, 2);
      } catch (_) {
        if (current === generation) output.textContent = "Rejected invalid or unsafe snapshot.";
      }
    });
    clear.addEventListener("click", () => {
      generation++;
      input.value = "";
      output.textContent = "No snapshot loaded.";
    });
  }
})(typeof globalThis === "undefined" ? this : globalThis);
