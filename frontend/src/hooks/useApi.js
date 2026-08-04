import { useEffect, useState } from "react";
import { getJSON } from "../api";

// Small fetch hook with loading + error states so every page degrades gracefully
// when the Flask backend is not running.
export function useApi(path, deps = []) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError(null);
    getJSON(path)
      .then((d) => alive && (setData(d), setLoading(false)))
      .catch((e) => alive && (setError(e), setLoading(false)));
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  return { data, error, loading };
}
