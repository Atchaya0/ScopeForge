# BriefReady architecture

The React workspace captures consent and maintains immutable analysed source, verified response, editable sections, checklist progress and reordered questions as session state. Evidence offsets index Unicode code points and are converted to array slices in the browser.

The FastAPI request guard limits input bytes, upload time, request rate and concurrent analyses. Input validation precedes provider network calls. The provider adapter selects only predefined HTTPS endpoints and sends JSON Schema with a separate system instruction. No tools or persistent request logging are enabled. Malformed output, transport errors and incomplete verification fall back to manual review.

The first call extracts candidates. The server locates unique spans in original text, drops duplicates by candidate ID and discards instruction-like analyst directives. The second call rechecks categorical and semantic entailment, polarity, condition and conflict against the source. Python rules independently handle overt ambiguity and conflict and control deliverable eligibility. Confirmed deliverables come from positive scope and feature records.

The decision engine maps verified items to applicable fields and assigns points once per field. Critical open decisions override the status. The composer builds editable sections from verified records and writes “To be confirmed.” for open decisions. Manual review emits ambiguity flags and no confirmed deliverables.

The deployed shape is one static frontend and one Uvicorn process with exact CORS origins. Behind a proxy, maintain trusted IP forwarding or configure rate limits for the actual peer topology.
