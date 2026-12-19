// 风和瞄点都用向右为正的整格数。仅在这一箭上比较，换弓后不替玩家重新瞄。
function shot(wind, aim, bow, assist) {
  const drift = wind - (bow ? Math.sign(wind) : 0);
  const offset = aim + drift;
  return { drift, offset, hit: Math.abs(offset) <= Number(assist) };
}

if (typeof module !== "undefined") module.exports = shot;
