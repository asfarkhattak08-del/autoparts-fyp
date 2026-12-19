import { useState } from "react";
import "./App.css";

const API = "http://localhost:8000";

export default function App() {
  const [files, setFiles] = useState([]);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [over, setOver] = useState(false);

  function addFiles(list) {
    const imgs = Array.from(list).filter((f) => f.type.startsWith("image/"));
    setFiles((prev) => [
      ...prev,
      ...imgs.map((f) => ({ file: f, url: URL.createObjectURL(f) })),
    ]);
    setResult(null);
    setError("");
  }

  function removeFile(i) {
    setFiles((prev) => prev.filter((_, idx) => idx !== i));
    setResult(null);
  }

  function clearAll() {
    setFiles([]);
    setResult(null);
    setError("");
  }

  async function identify() {
    setLoading(true);
    setError("");
    const form = new FormData();
    files.forEach((f) => form.append("files", f.file));
    try {
      const res = await fetch(`${API}/identify`, { method: "POST", body: form });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || "The server could not identify this image.");
      }
      setResult(await res.json());
    } catch (e) {
      setError(e.message || "Could not reach the server. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }

  const best = result && result.best_match;

  return (
    <div>
      <div className="header">
        <div className="logo">PartFinder</div>
        <div className="muted">Shop staff</div>
      </div>
      <div className="container">
        <h1>Identify an auto part</h1>
        <p className="sub">Upload one or more photos of the part from different views.</p>

        <div className="grid">
          <div className="card">
            <div
              className={"dropzone" + (over ? " over" : "")}
              onDragOver={(e) => {
                e.preventDefault();
                setOver(true);
              }}
              onDragLeave={() => setOver(false)}
              onDrop={(e) => {
                e.preventDefault();
                setOver(false);
                addFiles(e.dataTransfer.files);
              }}
            >
              <div style={{ fontWeight: 600 }}>Drag and drop photos here</div>
              <label className="btn outline" style={{ display: "inline-flex", alignItems: "center" }}>
                Browse files
                <input
                  type="file"
                  accept="image/*"
                  multiple
                  hidden
                  onChange={(e) => addFiles(e.target.files)}
                />
              </label>
            </div>

            {files.length > 0 && (
              <div className="thumbs">
                {files.map((f, i) => (
                  <div className="thumb" key={f.url}>
                    <img src={f.url} alt={f.file.name} />
                    <div className="muted" style={{ fontSize: 13 }}>
                      {f.file.name}
                    </div>
                    <button onClick={() => removeFile(i)}>Remove</button>
                  </div>
                ))}
              </div>
            )}

            <div className="row" style={{ marginTop: 20 }}>
              <button
                className="btn primary"
                disabled={files.length === 0 || loading}
                onClick={identify}
              >
                {loading ? "Identifying..." : "Identify part"}
              </button>
              <button className="btn plain" onClick={clearAll}>
                Clear
              </button>
            </div>
            {error && <div className="error">{error}</div>}

            {best && (
              <div className="best">
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span className="badge">BEST MATCH</span>
                  <span style={{ fontWeight: 600 }}>Match score {best.score}</span>
                </div>
                <h2 style={{ margin: "12px 0 16px" }}>{best.part_name}</h2>
                <div className="fields">
                  <div className="muted">Part number</div>
                  <div>
                    <b>{best.part_number}</b>
                  </div>
                  <div className="muted">Brand</div>
                  <div>{best.brand}</div>
                  <div className="muted">Category</div>
                  <div>{best.category}</div>
                </div>
                <div className="muted" style={{ marginTop: 16 }}>
                  Response time: {result.response_time_ms} ms
                </div>
              </div>
            )}

            {result && result.matches.length > 1 && (
              <div style={{ marginTop: 24 }}>
                <div style={{ fontWeight: 600, marginBottom: 8 }}>Other possible matches</div>
                {result.matches.slice(1).map((m) => (
                  <div className="other" key={m.part_id}>
                    <span>
                      {m.rank}. {m.part_name} ({m.part_number})
                    </span>
                    <span className="muted">{m.score}</span>
                  </div>
                ))}
              </div>
            )}
            {result && (
              <div className="muted" style={{ fontSize: 13, marginTop: 16 }}>
                Results are suggestions, not guaranteed identification.
              </div>
            )}
          </div>

          <div className="card">
            <h2 style={{ margin: "0 0 12px", fontSize: 18 }}>Tips for better results</h2>
            <ul className="tips" style={{ paddingLeft: 20, margin: 0 }}>
              <li>Take photos from at least two different sides.</li>
              <li>Include a close-up of any printed part number or brand mark.</li>
              <li>Use good lighting and keep the part centred and in focus.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
