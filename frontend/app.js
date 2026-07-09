const ingestForm = document.getElementById("ingest-form");
const ingestResult = document.getElementById("ingest-result");

const queryForm = document.getElementById("query-form");
const queryError = document.getElementById("query-error");
const answerBox = document.getElementById("answer-box");
const answerText = document.getElementById("answer-text");
const traceBox = document.getElementById("trace-box");
const traceTbody = document.getElementById("trace-tbody");

function setResultMessage(element, message, isError) {
  element.textContent = message;
  element.classList.toggle("error", Boolean(isError));
}

ingestForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  setResultMessage(ingestResult, "Ingesting...", false);

  const payload = {
    id: document.getElementById("doc-id").value,
    title: document.getElementById("doc-title").value,
    text: document.getElementById("doc-text").value,
  };

  try {
    const response = await fetch("/documents", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const detail = await response.text();
      throw new Error(detail || `Request failed with status ${response.status}`);
    }

    const data = await response.json();
    setResultMessage(
      ingestResult,
      `Indexed "${data.document_id}" into ${data.chunk_count} chunk(s).`,
      false
    );
  } catch (error) {
    setResultMessage(ingestResult, `Ingestion failed: ${error.message}`, true);
  }
});

queryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  setResultMessage(queryError, "", false);
  answerBox.classList.add("hidden");
  traceBox.classList.add("hidden");

  const payload = {
    query: document.getElementById("query-input").value,
    top_k: Number(document.getElementById("query-topk").value),
  };

  try {
    const response = await fetch("/agents/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const detail = await response.text();
      throw new Error(detail || `Request failed with status ${response.status}`);
    }

    const trace = await response.json();
    renderTrace(trace);
  } catch (error) {
    setResultMessage(queryError, `Query failed: ${error.message}`, true);
  }
});

function renderTrace(trace) {
  answerText.textContent = trace.final_answer || "(no answer produced — no evidence survived review)";
  answerBox.classList.remove("hidden");

  traceTbody.innerHTML = "";
  for (const step of trace.steps) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${step.role}</td>
      <td>${step.model_used}</td>
      <td>${step.latency_ms.toFixed(2)}</td>
      <td>${step.input_tokens}</td>
      <td>${step.output_tokens}</td>
      <td>${step.tool_calls.join(", ") || "—"}</td>
    `;
    traceTbody.appendChild(row);
  }
  traceBox.classList.remove("hidden");
}
