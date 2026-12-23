
export interface Transaction {
  id: number;
  transaction_date: string;
  description: string;
  amount: number;
  transaction_type: "income" | "expense";
  category: string;
}

export interface TransactionsResponse {
  total: number;
  transactions: Transaction[];
}
