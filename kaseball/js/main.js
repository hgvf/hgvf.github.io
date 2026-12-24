// Order matters: the runtime puts d3 and dash on window, core adds KL, and the two drawing files use all three.
import './runtime.js';
import './core.js';
import './chart.js';
import './evidence.js';
