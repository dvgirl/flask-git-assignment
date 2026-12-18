const express = require("express");
const path = require("path");

const app = express();
const port = Number(process.env.PORT || 3000);
const backendUrl = process.env.BACKEND_URL || "http://localhost:5000";

app.use(express.json({ limit: "10kb" }));
app.use(express.static(path.join(__dirname, "public")));

app.get("/healthz", (_request, response) => {
  response.json({ status: "ok" });
});

app.post("/submit", async (request, response) => {
  try {
    const backendResponse = await fetch(`${backendUrl}/api/submissions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request.body),
    });
    const result = await backendResponse.json();
    response.status(backendResponse.status).json(result);
  } catch (error) {
    console.error("Could not reach the Flask backend:", error);
    response.status(502).json({
      error: "The backend is unavailable. Please try again shortly.",
    });
  }
});

app.listen(port, "0.0.0.0", () => {
  console.log(`Frontend listening on port ${port}`);
});
