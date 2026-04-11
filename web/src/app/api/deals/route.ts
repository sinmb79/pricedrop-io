import { NextRequest, NextResponse } from "next/server";
import { getDeals } from "@/lib/queries";

export async function GET(request: NextRequest) {
  const { searchParams } = request.nextUrl;
  const status = searchParams.get("status") || "published";
  const page = Math.max(1, parseInt(searchParams.get("page") || "1", 10));
  const limit = Math.min(50, Math.max(1, parseInt(searchParams.get("limit") || "20", 10)));

  if (!["all", "published", "skipped"].includes(status)) {
    return NextResponse.json(
      { error: "status must be one of: all, published, skipped" },
      { status: 400 }
    );
  }

  try {
    const result = getDeals(status, page, limit);
    return NextResponse.json(result);
  } catch {
    return NextResponse.json(
      { error: "Database not available" },
      { status: 503 }
    );
  }
}
