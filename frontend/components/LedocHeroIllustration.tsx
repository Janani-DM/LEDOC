/** Hero illustration — filings flowing into meaning (brand stroke uses currentColor). */
export function LedocHeroIllustration() {
  return (
    <div
      className="relative flex min-h-[260px] w-full items-center justify-center pb-8 pt-6 md:min-h-[340px]"
      aria-hidden
    >
      <div
        className="pointer-events-none absolute inset-[-12%]"
        style={{
          background:
            "radial-gradient(ellipse 72% 60% at 55% 48%, rgba(0, 7, 45, 0.07) 0%, transparent 70%)",
        }}
      />

      <svg
        width="min(460px, 100%)"
        height="auto"
        viewBox="0 0 440 296"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="animate-float-vector relative z-[1] text-brand"
      >
        <defs>
          <linearGradient id="senseRiver" x1="0%" y1="42%" x2="100%" y2="56%">
            <stop offset="0%" stopColor="currentColor" stopOpacity="0.06" />
            <stop offset="38%" stopColor="currentColor" stopOpacity="0.38" />
            <stop offset="100%" stopColor="currentColor" stopOpacity="0.2" />
          </linearGradient>
        </defs>

        <path
          d="M 18 168 C 96 112, 118 232, 196 162 S 306 188, 408 152"
          stroke="url(#senseRiver)"
          strokeWidth="18"
          strokeLinecap="round"
          fill="none"
          opacity="0.9"
        />
        <path
          d="M 24 152 C 102 98, 132 244, 208 142 S 312 184, 422 136"
          stroke="currentColor"
          strokeWidth="2.6"
          strokeLinecap="round"
          opacity="0.4"
          fill="none"
        />
        <path
          d="M 30 198 C 108 252, 162 128, 248 176 S 338 214, 428 184"
          stroke="currentColor"
          strokeWidth="1.7"
          strokeLinecap="round"
          opacity="0.32"
          strokeDasharray="5 12"
          fill="none"
        />

        <g transform="translate(32,108) rotate(-7)">
          <rect x="0" y="16" width="136" height="168" rx="7" stroke="currentColor" strokeWidth="1.7" fill="white" />
          <path
            d="M 96 16 L 128 16 L 128 44 L 96 44 Z"
            fill="currentColor"
            fillOpacity="0.07"
          />
          <line x1="16" y1="52" x2="124" y2="52" stroke="currentColor" strokeOpacity="0.18" strokeWidth="1.2" />
          <line x1="16" y1="68" x2="112" y2="68" stroke="currentColor" strokeOpacity="0.14" strokeWidth="1.2" />
          <line x1="16" y1="84" x2="104" y2="84" stroke="currentColor" strokeOpacity="0.12" strokeWidth="1.2" />
        </g>

        <g transform="translate(248,72) rotate(5)">
          <rect x="0" y="0" width="152" height="196" rx="10" stroke="currentColor" strokeWidth="1.6" fill="white" />
          <rect x="14" y="28" width="124" height="8" rx="2" fill="currentColor" fillOpacity="0.08" />
          <rect x="14" y="48" width="96" height="6" rx="2" fill="currentColor" fillOpacity="0.06" />
          <rect x="14" y="64" width="108" height="6" rx="2" fill="currentColor" fillOpacity="0.05" />
          <circle cx="124" cy="156" r="14" stroke="currentColor" strokeOpacity="0.25" strokeWidth="1.4" fill="none" />
          <path d="M 118 156 L 122 160 L 132 148" stroke="currentColor" strokeOpacity="0.35" strokeWidth="1.6" fill="none" />
        </g>
      </svg>
    </div>
  );
}
