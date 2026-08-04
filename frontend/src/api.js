// All calls to the Flask backend go through here.
export const API = "http://127.0.0.1:5000/api";

export const getJSON = (path) => fetch(`${API}${path}`).then((r) => r.json());

export const postJSON = (path, body) =>
  fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((r) => r.json());

// build a chart image URL served by the backend
export const chartURL = (folder, file) => `${API}/charts/${folder}/${file}`;
