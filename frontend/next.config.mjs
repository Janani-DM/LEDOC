/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,

  images: {
    remotePatterns: [
      { protocol: "https", hostname: "img.clerk.com", pathname: "/**" },
      { protocol: "https", hostname: "images.clerk.dev", pathname: "/**" },
    ],
  },

  /**
   * Default is ~50 MiB; halves dev in-memory cache footprint for route handlers / ISR-style caches.
   * @see https://nextjs.org/docs/app/api-reference/config/next-config-js/caching
   */
  cacheMaxMemorySize: 25 * 1024 * 1024,

  /** Evict idle compiled entries sooner (smaller dev memory; pages may recompile more often). */
  onDemandEntries: {
    maxInactiveAge: 25 * 1000,
    pagesBufferLength: 2,
  },

  experimental: {
    /** Soft Turbopack heap guidance (bytes). Align with NODE_OPTIONS ~1536 MiB cap in npm scripts. */
    turbopackMemoryLimit: 1300 * 1024 * 1024,
    /** Keep filesystem cache on disk for speed; disable only if debugging disk/RAM tradeoffs. */
    turbopackFileSystemCacheForDev: true,
  },
};

export default nextConfig;
