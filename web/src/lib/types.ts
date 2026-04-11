export interface Deal {
  id: number;
  product_id: number;
  captured_at: string;
  price: number;
  drop_pct: number;
  status: "published" | "skipped";
  reason: string;
  title: string;
  category: string;
  product_url: string;
  provider_product_id: string;
}

export interface PriceSnapshot {
  id: number;
  captured_at: string;
  current_price: number;
}

export interface DealsResponse {
  deals: Deal[];
  total: number;
  page: number;
  limit: number;
}
