export default function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center">
      <span className="text-5xl">📭</span>
      <h2 className="mt-4 text-lg font-semibold text-gray-900">
        아직 딜이 없습니다
      </h2>
      <p className="mt-2 text-sm text-gray-500">
        파이프라인을 실행하면 여기에 감지된 딜이 표시됩니다.
      </p>
      <code className="mt-4 rounded-lg bg-gray-50 px-4 py-2 text-xs text-gray-600">
        pricedrop --category electronics --limit 10
      </code>
    </div>
  );
}
