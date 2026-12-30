
import {
  Boxes,
  ShoppingBag,
  ChartNoAxesCombined,
} from "lucide-react";

const businessModules = [
  {
    label: "Inventory",
    icon: Boxes,
  },
  {
    label: "Sales",
    icon: ShoppingBag,
  },
  {
    label: "Finance",
    icon: ChartNoAxesCombined,
  },
];

/**
 * Shared branding panel for authentication pages.
 *
 * Uses lightweight SVG decoration instead of
 * external images or animation dependencies.
 */
export function AuthBrandPanel() {
  return (
    <aside
      className="
        brand-gradient on-brand relative
        isolate hidden min-h-full flex-col
        justify-between overflow-hidden
        rounded-ui-xl p-8 text-on-brand
        lg:flex xl:p-12
      "
    >
      {/* Decorative botanical illustration */}
      <svg
        viewBox="0 0 400 600"
        fill="none"
        aria-hidden="true"
        focusable="false"
        className="
          pointer-events-none absolute
          -bottom-20 -right-24 -z-10
          h-[85%] w-auto opacity-15
        "
      >
        <g
          stroke="currentColor"
          strokeWidth="1.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M240 600C210 440 110 260 220 30" />

          <path d="M192 460C60 440 15 340 35 250C145 280 190 360 192 460Z" />

          <path d="M164 365C255 345 330 260 320 175C210 200 165 270 164 365Z" />

          <path d="M163 280C65 250 40 160 65 90C145 125 180 195 163 280Z" />

          <path d="M186 185C280 160 315 80 290 15C220 55 185 110 186 185Z" />

          <path d="M215 530C320 490 360 390 340 315C245 360 210 440 215 530Z" />

          <path d="M192 460L70 300" />
          <path d="M164 365L285 220" />
          <path d="M163 280L90 130" />
          <path d="M186 185L270 55" />
          <path d="M215 530L315 365" />
        </g>
      </svg>

      {/* Business identity */}
      <div className="flex items-center gap-4">
        <div
          aria-hidden="true"
          className="
            flex size-14 shrink-0
            items-center justify-center
            rounded-ui-md border border-gold/60
            font-brand text-3xl text-gold-light
          "
        >
          V
        </div>

        <div>
          <p className="font-brand text-xl">
            Dr. Veena&apos;s
          </p>

          <p
            className="
              mt-1 text-[10px] font-medium
              tracking-[0.18em] text-gold-light
              uppercase
            "
          >
            Skin &amp; Hair Care
          </p>
        </div>
      </div>

      {/* Brand message */}
      <div className="relative py-16">
        <div
          className="
            mb-6 h-px w-12 bg-gold/70
          "
        />

        <p
          className="
            mb-5 text-xs font-medium
            tracking-[0.2em] text-gold-light
            uppercase
          "
        >
          Business workspace
        </p>

        <p
          className="
            brand-heading max-w-lg
            text-4xl leading-[1.15]
            xl:text-5xl 2xl:text-6xl
          "
        >
          Care for your business.
          <span
            className="
              mt-2 block italic text-gold-light
            "
          >
            Beautifully.
          </span>
        </p>

        <p
          className="
            mt-6 max-w-sm text-sm
            leading-relaxed text-white/75
            xl:text-base
          "
        >
          Everything you need to manage, monitor
          and grow. In one place.
        </p>
      </div>

      {/* Business modules */}
      <div className="border-t border-white/15 pt-6">
        <div className="flex flex-wrap items-center gap-5">
          {businessModules.map(({ label, icon: Icon }) => (
            <div
              key={label}
              className="
                flex items-center gap-2
                text-xs text-white/75
              "
            >
              <Icon
                aria-hidden="true"
                className="size-4 text-gold-light"
              />

              <span>{label}</span>
            </div>
          ))}
        </div>
      </div>
    </aside>
  );
}
