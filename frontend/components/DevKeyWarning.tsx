'use client';

import { isUsingDevKeys } from '@/lib/clerk-check';

export function DevKeyWarning() {
  if (!isUsingDevKeys()) return null;

  return (
    <div className="border-b border-amber-200 bg-amber-50 px-4 py-2 text-center text-sm text-amber-900">
      <strong>Dev mode:</strong> Clerk development keys active. Not suitable for production.
    </div>
  );
}