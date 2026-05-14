/**
 * Clerk environment validation - prevents production deployment with dev keys
 */

export function validateClerkEnvironment() {
  if (
    process.env.NODE_ENV === 'production' &&
    process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY?.startsWith('pk_test_')
  ) {
    throw new Error(
      'Clerk development keys detected in production build. ' +
      'Replace with pk_live_ keys from your Clerk dashboard before deploying.'
    );
  }
}

export function isUsingDevKeys(): boolean {
  return Boolean(process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY?.startsWith('pk_test_'));
}