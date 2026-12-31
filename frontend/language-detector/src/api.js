const API_BASE = (
  import.meta.env.VITE_API_URL ?? "http://localhost:5800"
).replace(/\/$/, "");

export async function detectLanguage(text) {
  const response = await fetch(`${API_BASE}/detect`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text }),
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(data?.error ?? "Failed to identify language.");
  }

  return data;
}
