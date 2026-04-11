import { NextRequest, NextResponse } from "next/server";
import { getDealById } from "@/lib/queries";

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;
  const dealId = parseInt(id, 10);
  if (isNaN(dealId)) {
    return NextResponse.json({ error: "Invalid deal ID" }, { status: 400 });
  }

  try {
    const deal = getDealById(dealId);
    if (!deal) {
      return NextResponse.json({ error: "Deal not found" }, { status: 404 });
    }
    return NextResponse.json(deal);
  } catch {
    return NextResponse.json(
      { error: "Database not available" },
      { status: 503 }
    );
  }
}
