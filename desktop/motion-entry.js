import {easeOutCubic, easeInOutCubic, Vector2} from "@motion-canvas/core";
window.Motion = {
  ease: t => easeOutCubic(t),
  along: (a,b,t) => {
    const v = Vector2.lerp(new Vector2(...a), new Vector2(...b), easeInOutCubic(t));
    return [v.x, v.y];
  }
};
