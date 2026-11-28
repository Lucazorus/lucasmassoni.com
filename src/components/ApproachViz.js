"use client";

// Visuels animés de « Comment se passe une mission » : un mini-scénario par
// étape, dans le même vocabulaire que les cartes de services (panneaux,
// pastilles, paquets). Les séquences sont synchronisées en SMIL sur un cycle.

const SAGE = "#7aa595";
const SAGEB = "#9ccab8";
const BLUE = "#6f9caf";
const AMBER = "#f2a516";
const INKTXT = "#f3f5f2";
const LINE = "rgba(255,255,255,0.14)";
const PANEL = "rgba(255,255,255,0.05)";

// Apparaît à `t` (fraction du cycle), reste visible, disparaît en fin de cycle.
function Appear({ t, until = 0.93, dur = 8, children }) {
  const a = Math.min(t + 0.03, until - 0.01);
  const b = Math.min(until + 0.02, 0.99);
  return (
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes={`0;${t};${a};${until};${b};1`} dur={`${dur}s`} repeatCount="indefinite" />
      {children}
    </g>
  );
}

function Packet({ path, dur = 2, begin = "0s", color = SAGEB, r = 3.5 }) {
  return (
    <circle r={r} fill={color}>
      <animateMotion dur={`${dur}s`} begin={begin} repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines="0.45 0 0.25 1">
        <mpath href={`#${path}`} />
      </animateMotion>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur={`${dur}s`} begin={begin} repeatCount="indefinite" />
    </circle>
  );
}

const Check = ({ x, y, s = 1 }) => (
  <path d={`M${x - 3.5 * s} ${y} l${2.6 * s} ${2.6 * s} l${4.6 * s} ${-5.2 * s}`} fill="none" stroke="#0c1513" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
);

// Cadrage : l'existant entre dans le périmètre, les points se cochent,
// puis le prix et la date se fixent et le cadrage est validé.
function ScopeViz({ L }) {
  const sources = ["CRM", "Excel", "ERP"];
  const rows = [70, 52, 86, 60];
  return (
    <svg className="viz" viewBox="0 0 420 160" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <g transform="translate(14 14)">
        <rect width="92" height="132" rx="10" fill={PANEL} stroke={LINE} />
        <text x="10" y="17" className="viz-lab">{L.existing}</text>
        {sources.map((s, i) => (
          <g key={s} transform={`translate(10 ${30 + i * 32})`}>
            <rect width="72" height="22" rx="11" fill="rgba(255,255,255,0.05)" stroke={LINE} />
            <circle cx="12" cy="11" r="3" fill={[SAGE, AMBER, BLUE][i]} />
            <text x="22" y="15" className="viz-txt">{s}</text>
          </g>
        ))}
      </g>
      <g className="mv-lanes">
        <path id="ap-s1" d="M96 55 C 120 55, 122 80, 148 80" />
        <path id="ap-s2" d="M96 87 L 148 80" />
        <path id="ap-s3" d="M96 119 C 120 119, 122 80, 148 80" />
      </g>
      <Packet path="ap-s1" dur={2.2} begin="0s" color={SAGE} r={3} />
      <Packet path="ap-s2" dur={2} begin="0.7s" color={AMBER} r={3} />
      <Packet path="ap-s3" dur={2.4} begin="1.3s" color={BLUE} r={3} />
      <g transform="translate(150 14)">
        <rect width="130" height="132" rx="10" fill="rgba(122,165,149,0.08)" stroke="rgba(122,165,149,0.4)" />
        <text x="12" y="17" className="viz-lab viz-lab--sage">{L.scope}</text>
        {rows.map((w, i) => (
          <g key={i} transform={`translate(12 ${34 + i * 24})`}>
            <rect width="12" height="12" rx="3" fill="rgba(255,255,255,0.05)" stroke={LINE} />
            <Appear t={0.1 + i * 0.1}>
              <rect width="12" height="12" rx="3" fill={SAGEB} />
              <Check x={6} y={6.4} s={0.8} />
            </Appear>
            <rect x="20" y="3" width={w} height="6" rx="3" fill="rgba(255,255,255,0.16)" />
          </g>
        ))}
      </g>
      <g transform="translate(294 14)">
        {[[L.price, L.priceVal, 0.52], [L.date, L.dateVal, 0.6]].map(([lab, val, t], i) => (
          <g key={lab} transform={`translate(0 ${i * 46})`}>
            <rect width="112" height="38" rx="10" fill={PANEL} stroke={LINE} />
            <text x="10" y="15" className="viz-lab">{lab}</text>
            <g>
              <animate attributeName="opacity" values="1;1;0;0;1" keyTimes={`0;${t};${t + 0.03};0.93;1`} dur="8s" repeatCount="indefinite" />
              <text x="10" y="30" className="viz-num viz-num--sm" fill="rgba(255,255,255,0.22)">· · ·</text>
            </g>
            <Appear t={t}>
              <text x="10" y="30" className="viz-num viz-num--sm" fill={INKTXT}>{val}</text>
            </Appear>
          </g>
        ))}
        <Appear t={0.7}>
          <g transform="translate(18 100) rotate(-6 38 13)">
            <rect width="76" height="26" rx="13" fill="none" stroke={SAGEB} strokeWidth="2" />
            <text x="38" y="17" textAnchor="middle" className="viz-lab viz-lab--sage">{L.agreed}</text>
          </g>
        </Appear>
      </g>
    </svg>
  );
}

// Développement : les lots se remplissent l'un après l'autre ; chacun passe
// par une démo, puis il est testé avant que le suivant commence.
function BatchViz({ L }) {
  const lots = [0, 1, 2, 3];
  const D = 9;
  return (
    <svg className="viz" viewBox="0 0 420 160" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <g className="mv-lanes">
        <path d="M14 136 L 406 136" />
      </g>
      {lots.map((i) => {
        const t = 0.04 + i * 0.2;
        const x = 14 + i * 100;
        return (
          <g key={i} transform={`translate(${x} 18)`}>
            <rect width="92" height="80" rx="10" fill={PANEL} stroke={LINE} />
            <text x="10" y="17" className="viz-lab">{L.lot} {i + 1}</text>
            {[0, 1, 2].map((r) => (
              <rect key={r} x="10" y={28 + r * 10} width={[60, 44, 52][r]} height="5" rx="2.5" fill="rgba(255,255,255,0.12)" />
            ))}
            <rect x="10" y="64" width="72" height="6" rx="3" fill="rgba(255,255,255,0.1)" />
            <rect x="10" y="64" width="0" height="6" rx="3" fill={SAGEB}>
              <animate attributeName="width" values="0;0;72;72;0" keyTimes={`0;${t};${t + 0.1};0.93;1`} dur={`${D}s`} repeatCount="indefinite" />
            </rect>
            <Appear t={t + 0.1} dur={D}>
              <circle cx="78" cy="13" r="7" fill={SAGEB} />
              <Check x={78} y={13.4} s={0.75} />
            </Appear>
            <g transform="translate(14 108)">
              <Appear t={t + 0.1} until={t + 0.16} dur={D}>
                <rect width="64" height="20" rx="10" fill="rgba(242,165,22,0.14)" stroke="rgba(242,165,22,0.55)" />
                <text x="32" y="14" textAnchor="middle" className="viz-lab viz-lab--amber">{L.demo}</text>
              </Appear>
              <Appear t={t + 0.16} dur={D}>
                <rect width="64" height="20" rx="10" fill="rgba(122,165,149,0.16)" stroke={SAGEB} />
                <text x="32" y="14" textAnchor="middle" className="viz-lab viz-lab--sage">{L.tested}</text>
              </Appear>
            </g>
          </g>
        );
      })}
    </svg>
  );
}

// Passation : la documentation s'écrit, les équipes sont formées une à une,
// le statut passe de la recette à la production, le support reste joignable.
function HandoverViz({ L }) {
  const lines = [88, 70, 80, 54, 76, 62];
  const users = [0, 1, 2, 3, 4, 5];
  return (
    <svg className="viz" viewBox="0 0 420 160" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <g transform="translate(14 14)">
        <rect width="112" height="132" rx="10" fill={PANEL} stroke={LINE} />
        <text x="10" y="17" className="viz-lab">{L.doc}</text>
        {lines.map((w, i) => (
          <Appear key={i} t={0.04 + i * 0.06}>
            <rect x="10" y={30 + i * 16} width={w} height="6" rx="3" fill={i === 0 ? SAGEB : "rgba(255,255,255,0.2)"} />
          </Appear>
        ))}
      </g>
      <g transform="translate(140 14)">
        <rect width="134" height="132" rx="10" fill={PANEL} stroke={LINE} />
        <text x="10" y="17" className="viz-lab">{L.training}</text>
        {users.map((i) => {
          const cx = 28 + (i % 3) * 39;
          const cy = 52 + Math.floor(i / 3) * 46;
          const user = (fill) => (
            <>
              <circle cx={cx} cy={cy - 7} r="6" fill={fill} />
              <path d={`M${cx - 11} ${cy + 14} a11 11 0 0 1 22 0 z`} fill={fill} />
            </>
          );
          return (
            <g key={i}>
              {user("rgba(255,255,255,0.14)")}
              <Appear t={0.36 + i * 0.05}>{user(SAGEB)}</Appear>
            </g>
          );
        })}
      </g>
      <g transform="translate(288 14)">
        <rect width="118" height="132" rx="10" fill={PANEL} stroke={LINE} />
        <text x="10" y="17" className="viz-lab">{L.status}</text>
        <g transform="translate(10 30)">
          <g>
            <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.7;0.74;0.95;1" dur="8s" repeatCount="indefinite" />
            <rect width="98" height="24" rx="12" fill="rgba(242,165,22,0.14)" stroke="rgba(242,165,22,0.55)" />
            <circle cx="14" cy="12" r="3.5" fill={AMBER} />
            <text x="24" y="16" className="viz-lab viz-lab--amber">{L.uat}</text>
          </g>
          <g opacity="0">
            <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.7;0.74;0.95;1" dur="8s" repeatCount="indefinite" />
            <rect width="98" height="24" rx="12" fill="rgba(122,165,149,0.18)" stroke={SAGEB} />
            <circle cx="14" cy="12" r="3.5" fill={SAGEB} />
            <text x="24" y="16" className="viz-lab viz-lab--sage">{L.live}</text>
          </g>
        </g>
        <text x="10" y="84" className="viz-lab">{L.support}</text>
        <path d="M10 108 L34 108 L40 96 L48 120 L56 102 L62 108 L108 108" fill="none" stroke="rgba(156,202,184,0.55)" strokeWidth="1.5" strokeLinejoin="round" />
        <circle cx="108" cy="108" r="3.5" fill={SAGEB}>
          <animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite" />
        </circle>
      </g>
    </svg>
  );
}

export const STEP_VIZ = [ScopeViz, BatchViz, HandoverViz];
