export function normalizeQuantity(value) {
  const quantity = Number(value);
  if (!Number.isInteger(quantity) || quantity < 1 || quantity > 12) throw new RangeError("Quantity must be an integer from 1 to 12.");
  return quantity;
}

export function calculateQuote(quantity, unitPrice = 18.5) {
  const count = normalizeQuantity(quantity);
  if (!Number.isFinite(unitPrice) || unitPrice < 0) throw new RangeError("Unit price must be a non-negative number.");
  return { quantity: count, unitPrice, total: Number((count * unitPrice).toFixed(2)) };
}

export class LatestRequestCoordinator {
  #version = 0;
  #controller = null;

  async run(task, handlers = {}) {
    if (typeof task !== "function") throw new TypeError("task must be a function.");
    this.#controller?.abort();
    const version = ++this.#version;
    const controller = new AbortController();
    this.#controller = controller;
    handlers.onStart?.({ version });
    try {
      const value = await task({ signal: controller.signal, version });
      if (version !== this.#version || controller.signal.aborted) return { status: "stale", version };
      handlers.onCommit?.(value, { version });
      return { status: "committed", version, value };
    } catch (error) {
      if (version !== this.#version || controller.signal.aborted || error?.name === "AbortError") return { status: "stale", version };
      handlers.onError?.(error, { version });
      return { status: "failed", version, error };
    }
  }

  cancel() {
    this.#version++;
    this.#controller?.abort();
    this.#controller = null;
  }
}

export function delayedQuote(quantity, delay, { signal } = {}) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => resolve(calculateQuote(quantity)), delay);
    signal?.addEventListener("abort", () => {
      clearTimeout(timer);
      reject(new DOMException("Request aborted", "AbortError"));
    }, { once: true });
  });
}
