// 044 직접 그린 블록 마을 도형. 게임·원본 영상의 캐릭터·맵을 본뜨지 않고 이 편용으로 새로 그렸다. overlay.html과 cover.html이 함께 쓴다.
// 이장님 = 밀짚모자 + 초록 조끼 + 확성기
function folk({ shirt = '#5A8FD8', pants = '#2E3A4A', skin = '#F3C79B', hat = false, vest = false, mega = false, up = false, horn = '#FFD400' } = {}) {
  const box = (x, y, w, h, c, d = 12) => `<path d="M${x + w} ${y}l${d} ${-d * .7}v${h}l${-d} ${d * .7}z" fill="${c}" style="filter:brightness(.68)"/><path d="M${x} ${y}l${d} ${-d * .7}h${w}l${-d} ${d * .7}z" fill="${c}" style="filter:brightness(1.16)"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/>`;
  return `<svg viewBox="0 0 260 340" style="overflow:visible">
  ${box(78, 232, 46, 92, pants)}${box(128, 232, 46, 92, pants)}
  ${up ? box(182, 62, 32, 96, shirt) + box(182, 40, 32, 24, skin) : box(178, 142, 32, 84, shirt) + box(178, 224, 32, 20, skin)}
  ${box(76, 138, 100, 96, shirt)}${vest ? `<path d="M76 138h34v96h-34zM142 138h34v96h-34z" fill="#2F8F4E"/><rect x="84" y="196" width="20" height="16" fill="#246F3D"/><rect x="148" y="196" width="20" height="16" fill="#246F3D"/>` : ''}
  ${mega ? box(40, 126, 34, 30, shirt) + `<path d="M-52 44L22 78V122L-52 156Z" fill="${horn}"/><path d="M-52 44L-62 40V160L-52 156Z" fill="#fff"/><rect x="22" y="80" width="30" height="40" rx="5" fill="#E5484D"/>` + box(34, 104, 28, 26, skin, 8) : box(42, 142, 32, 84, shirt) + box(42, 224, 32, 20, skin)}
  ${box(80, 56, 92, 80, skin, 14)}<rect x="100" y="86" width="11" height="17" rx="4" fill="#1B1B1B"/><rect x="141" y="86" width="11" height="17" rx="4" fill="#1B1B1B"/><path d="M108 112q18 16 36 0" stroke="#1B1B1B" stroke-width="6" fill="none" stroke-linecap="round"/>
  ${hat ? `<path d="M34 62L56 42H206L226 62Z" fill="#E2B661"/><rect x="34" y="60" width="192" height="12" fill="#C2923E"/>` + box(86, 16, 80, 34, '#EBC274', 14) + `<rect x="86" y="40" width="80" height="11" fill="#D13B3B"/>` : box(80, 40, 92, 24, '#3A2A20', 14)}</svg>`;
}
const CHIEF = { shirt: '#F2F4F7', pants: '#4B5563', hat: true, vest: true, mega: true };
function house(c, r) { return `<svg viewBox="0 0 260 220" style="overflow:visible"><path d="M30 100H190V210H30Z" fill="${c}"/><path d="M190 100L236 76V186L190 210Z" fill="${c}" style="filter:brightness(.7)"/><path d="M14 104L60 40H200L206 104Z" fill="${r}"/><path d="M206 104L200 40L252 76Z" fill="${r}" style="filter:brightness(.7)"/><rect x="54" y="136" width="42" height="74" fill="#6B4A2E"/><rect x="122" y="130" width="44" height="40" fill="#BFE6FF" stroke="#fff" stroke-width="6"/></svg>`; }
