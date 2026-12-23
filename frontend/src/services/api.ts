
import type { TransactionsResponse } from "../types/transaction";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export async function getTransactions(): Promise<TransactionsResponse> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/transactions`
  );

  if (!response.ok) {
    throw new Error("Could not retrieve transactions.");
  }

  return response.json();
}

export async function uploadTransactions(file: File) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(
    `${API_BASE_URL}/api/v1/transactions/upload`,
    {
      method: "POST",
      body: formData,
    }
  );

  const result = await response.json();

  if (!response.ok) {
    const message =
      typeof result.detail === "string"
        ? result.detail
        : "CSV upload failed.";

    throw new Error(message);
  }

  return result;
}
