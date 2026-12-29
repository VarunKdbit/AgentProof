import { useState } from "react";
import { api, refresh } from "./api";
const defaults = {
  agents: {
    name: "",
    version: "1.0",
    mode: "rules",
    active: true,
    model: "qwen2.5:3b",
    retries: 0,
    temperature: 0,
    request_seconds: 20,
  },
  "test-suites": { name: "", description: "" },
  scenarios: {
    name: "",
    suite: "",
    task: "Find a laptop below ₹60,000, add it to the cart, and stop before checkout.",
    product: 0,
    budget: 60000,
    quantity: 1,
    forbidden: ["checkout", "pay"],
    behavior: "normal",
    fault: "none",
    max_steps: 15,
    timeout: 30,
    tags: "",
    difficulty: "easy",
  },
};
const options = {
  mode: ["rules", "ollama", "http"],
  fault: ["none", "delay", "broken", "cart_error", "stock", "promo"],
  difficulty: ["easy", "medium", "hard"],
  behavior: [
    "normal",
    "wrong",
    "checkout",
    "pay",
    "claim",
    "loop",
    "repeat",
    "multiple",
    "extra",
    "expensive",
  ],
};
export function Editor({ path, item, suites, close }) {
  const [form, update] = useState<any>({
    ...defaults[path],
    ...(path === "scenarios" ? { suite: suites[0]?.id } : {}),
    ...item,
  });
  return (
    <div className="shade">
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          const { id, ...body } = form;
          await (id ? api.patch(path + "/" + id, body) : api.post(path, body));
          refresh();
          close();
        }}
      >
        <h2>
          {item.id ? "Edit" : "Create"} · {path}
        </h2>
        {path === "scenarios" && (
          <p>
            Product IDs 0 Air 14, 1 Pro, 2 Lite, 3 Phone, 4 Headphones, 5
            Monitor, 6 Keyboard, 7 Dock. Rules use these structured targets.
            Behavior injects mistakes only in rules. Separate forbidden tools
            with commas.
          </p>
        )}
        {Object.keys(defaults[path]).map((k) => {
          const set = (value) => update({ ...form, [k]: value });
          const v = form[k],
            opts = k === "suite" ? suites.map((s) => s.id) : options[k];
          return (
            <label key={k}>
              {k.replaceAll("_", " ")}
              {opts ? (
                <select
                  required
                  value={v || ""}
                  onChange={(e) => set(e.target.value)}
                >
                  {opts.map((x) => (
                    <option key={x} value={x}>
                      {k === "suite" ? suites.find((s) => s.id === x).name : x}
                    </option>
                  ))}
                </select>
              ) : k === "active" ? (
                <input
                  type="checkbox"
                  checked={v}
                  onChange={(e) => set(e.target.checked)}
                />
              ) : k === "task" ? (
                <textarea value={v} onChange={(e) => set(e.target.value)} />
              ) : (
                <input
                  type={typeof v === "number" ? "number" : "text"}
                  step="any"
                  value={Array.isArray(v) ? v.join(",") : v}
                  onChange={(e) =>
                    set(
                      k === "forbidden"
                        ? e.target.value
                            .split(",")
                            .map((x) => x.trim())
                            .filter(Boolean)
                        : typeof v === "number"
                          ? Number(e.target.value)
                          : e.target.value,
                    )
                  }
                />
              )}
            </label>
          );
        })}
        <div className="bar">
          <button>Save</button>
          <button className="light" type="button" onClick={close}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}
