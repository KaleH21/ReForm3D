import { useId } from 'react';
import type { Kind } from '../../shared/api/projects';

const palette = {
  object: ['#bc512e', '#ffa26e', '#e87747', '#963e2a'],
  product: ['#20636c', '#68b8b4', '#318589', '#10434e'],
  electronics: ['#176457', '#49af92', '#208673', '#124c44'],
  character: ['#284d90', '#7faffc', '#4267bd', '#192f60'],
};

export function Illustration({ kind }: { kind: Kind }) {
  const id = useId();
  const [edge, light, mid, dark] = palette[kind];
  const paint = `url(#${id})`;
  return (
    <svg viewBox="0 0 180 160" className="illustration" aria-hidden="true">
      <defs>
        <linearGradient id={id}>
          <stop stopColor={edge} />
          <stop offset=".27" stopColor={light} />
          <stop offset=".55" stopColor={mid} />
          <stop offset="1" stopColor={dark} />
        </linearGradient>
        <radialGradient id={`${id}shadow`}>
          <stop stopColor="#203843" stopOpacity=".33" />
          <stop offset="1" stopColor="#203843" stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse cx="96" cy="133" rx="71" ry="14" fill={`url(#${id}shadow)`} />
      {kind === 'object' && (
        <g>
          <path d="M105 59C172 25 157 106 110 108" stroke={dark} strokeWidth="15" fill="none" />
          <path d="M107 56C170 27 154 97 115 103" stroke={mid} strokeWidth="9" fill="none" />
          <path
            d="M54 32Q63 52 48 65C22 88 34 119 51 130Q80 142 109 130C129 116 137 88 112 65Q97 52 106 32Z"
            fill={paint}
          />
          <path
            d="M37 81Q78 98 124 81L126 89Q78 105 35 89ZM35 95Q80 111 126 95L126 99Q80 115 35 99Z"
            fill="#ffe1ad"
            opacity=".92"
          />
          <ellipse cx="80" cy="32" rx="27" ry="8" fill="#ffbd8e" />
          <ellipse cx="80" cy="32" rx="22" ry="5.5" fill="#833620" />
          <path
            d="M55 61Q38 77 43 86"
            stroke="#ffe6ba"
            strokeWidth="4"
            fill="none"
            opacity=".45"
            strokeLinecap="round"
          />
        </g>
      )}
      {kind === 'product' && (
        <g>
          <path
            d="M74 38H106V49C106 57 123 55 123 71V125C123 140 57 140 57 125V71C57 55 74 57 74 49Z"
            fill={paint}
          />
          <path d="M57 76Q83 88 123 76V116Q85 129 57 116Z" fill="#f8ecd1" />
          <path d="M105 81Q115 80 123 76V116L105 121Z" fill="#c8bfa8" opacity=".6" />
          <path d="M72 28H108V43Q90 51 72 43Z" fill="#263f43" />
          <ellipse cx="90" cy="28" rx="18" ry="5" fill="#577175" />
          <path
            d="M90 28V16H61L53 20"
            stroke="#20383d"
            fill="none"
            strokeWidth="8"
            strokeLinejoin="round"
          />
          <path d="M78 102Q69 95 72 89Q84 90 82 102Q82 92 95 92Q93 104 78 102Z" fill={mid} />
          <path d="M68 108L95 111M74 114L89 116" stroke={dark} strokeWidth="2" />
          <path d="M66 68V77" stroke="white" opacity=".5" strokeWidth="5" strokeLinecap="round" />
        </g>
      )}
      {kind === 'electronics' && (
        <g transform="translate(85 83) matrix(.85 .42 -.68 .54 0 0)">
          <rect x="-62" y="-40" width="132" height="91" rx="9" fill={dark} />
          <rect x="-67" y="-46" width="132" height="91" rx="9" fill={paint} />
          <path
            d="M-46-23H-19L2-3H42M-45-14H-24L6 15H47M-42 20H-30L-16 6H10"
            stroke="#9ae0bd"
            fill="none"
            strokeWidth="2"
          />
          {[-56, 54].flatMap((x) =>
            [-35, 34].map((y) => (
              <circle
                key={`${x},${y}`}
                cx={x}
                cy={y}
                r="5"
                fill="#1d383c"
                stroke="#dfcc88"
                strokeWidth="3"
              />
            )),
          )}
          {Array.from({ length: 8 }, (_, i) => i * 12 - 43).map((x) => (
            <g key={x}>
              <path d={`M${x} 34l13 17M${x} -35l-13 -17`} stroke="#bd8b49" strokeWidth="5" />
              <path
                d={`M${x - 1} 33l13 17M${x - 1} -36l-13 -17`}
                stroke="#ffe4a4"
                strokeWidth="2"
              />
              <path d={`M${x / 2} -25v45`} stroke="#e0e2df" strokeWidth="4" />
            </g>
          ))}
          <rect x="-24" y="-20" width="48" height="36" rx="3" fill="#172932" />
          <rect x="-29" y="-25" width="48" height="36" rx="3" fill="#35444e" />
          <circle cx="-22" cy="-18" r="3" fill="#a0b4b8" />
          <rect x="32" y="-21" width="16" height="19" fill="#e1bf73" />
          <rect x="-60" y="-14" width="20" height="27" fill="#c3d2d3" />
        </g>
      )}
      {kind === 'character' && (
        <g strokeLinecap="round" strokeLinejoin="round">
          <path d="M89 83L64 106L36 96" stroke="#9a523c" strokeWidth="13" fill="none" />
          <path d="M36 96L29 105L26 91Z" fill="#243855" stroke="#243855" strokeWidth="7" />
          <path d="M92 83L120 90L108 128" fill="none" stroke="#da875b" strokeWidth="14" />
          <path d="M107 127L123 133H105Z" fill="#283954" stroke="#283954" strokeWidth="8" />
          <path d="M77 70L100 74L117 82L109 99L91 94L78 99L66 87Z" fill="#233752" />
          <path d="M107 47L126 66L144 47" fill="none" stroke="#a45336" strokeWidth="10" />
          <path d="M88 40Q101 33 116 45L101 62L97 79L72 73Z" fill={paint} />
          <path d="M80 59L102 65L100 69L78 63Z" fill="#dce5ff" />
          <path d="M94 47L67 49L52 68" fill="none" stroke="#de8a5c" strokeWidth="11" />
          <path d="M104 39l6-13" stroke="#ac583d" strokeWidth="11" />
          <ellipse cx="114" cy="27" rx="11" ry="13" fill="#e79767" />
          <path d="M102 32Q90 12 110 10Q128 6 129 21L112 20L109 30Z" fill="#2d303c" />
          <circle cx="121" cy="26" r="1.7" fill="#283440" />
          <path d="M92 41L83 44" stroke={light} strokeWidth="13" />
        </g>
      )}
    </svg>
  );
}
