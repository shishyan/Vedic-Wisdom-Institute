/**
 * Guru Kula Desam (https://gurukuladesam.org) — Deterministic Symbolic Verification Suite
 * File: assets/js/guru-tools.js
 *
 * 100% deterministic, ZERO-eval, safe local verification tools for Indian Board
 * Grade 6–12 students (CBSE, ICSE, Samacheer Kalvi, Maharashtra, UP, State Boards):
 *   1. evaluateArithmetic(expr, opts)       — Safe recursive-descent math parser
 *   2. solveLinearOrQuadratic(text)         — Symbolic linear & quadratic equation solver
 *   3. balanceChemicalEquation(text)        — Exact BigInt rational RREF stoichiometry balancer
 *   4. computeMolarMass(formula)            — IUPAC molar mass calculator (elements 1–36 + Ag,I,Ba,Au,Hg,Pb,U,Sn,Pt)
 *   5. checkPhysicsFormula(text)            — Grade 6–12 Physics formula solver & SI unit verifier
 *   6. checkAccountancyBalance(text)        — Dr/Cr trial balance, Assets=L+C, Class 12 ratios
 *   7. checkEconomicsCalc(text)             — % change, Price Elasticity (Ed), GDP identity, MPC/MPS multiplier
 *   8. runVerificationSuite(question, tools)— Master dispatcher producing verified facts & prompt scratchpad
 *
 * Exposes `window.GKD_GURU_TOOLS` in browsers and `module.exports` in CommonJS/Node.
 */
(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root && typeof root === "object") {
    root.GKD_GURU_TOOLS = api;
  }
})(typeof window !== "undefined" ? window : typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  // =========================================================================
  // Shared Numeric & Formatting Helpers
  // =========================================================================
  const EPS = 1e-10;

  function cleanZero(n) {
    return Math.abs(n) < 1e-12 ? 0 : n;
  }

  function formatNumber(n, maxDecimals) {
    if (typeof n !== "number" || !Number.isFinite(n)) return String(n);
    const val = cleanZero(n);
    if (Math.abs(val - Math.round(val)) < 1e-10) {
      return String(Math.round(val));
    }
    const dec = typeof maxDecimals === "number" ? maxDecimals : 6;
    return String(Number(val.toFixed(dec)));
  }

  function gcdInt(a, b) {
    a = Math.abs(Math.round(a));
    b = Math.abs(Math.round(b));
    while (b !== 0) {
      const t = a % b;
      a = b;
      b = t;
    }
    return a || 1;
  }

  function toExactFraction(val, maxDen) {
    if (!Number.isFinite(val)) return null;
    const v = cleanZero(val);
    if (Math.abs(v - Math.round(v)) < 1e-10) {
      return String(Math.round(v));
    }
    const limit = maxDen || 1000;
    const sign = v < 0 ? -1 : 1;
    const absV = Math.abs(v);
    let bestNum = Math.round(absV);
    let bestDen = 1;
    let bestErr = Math.abs(absV - bestNum);
    for (let d = 1; d <= limit; d++) {
      const n = Math.round(absV * d);
      const err = Math.abs(absV - n / d);
      if (err < bestErr) {
        bestErr = err;
        bestNum = n;
        bestDen = d;
        if (err < 1e-11) break;
      }
    }
    if (bestErr < 1e-9 && bestDen > 1) {
      const g = gcdInt(bestNum, bestDen);
      return `${sign < 0 ? "-" : ""}${bestNum / g}/${bestDen / g}`;
    }
    return null;
  }

  function normalizeMathText(raw) {
    return String(raw == null ? "" : raw)
      .replace(/\u2212|\u2013|\u2014/g, "-")
      .replace(/\u00D7|\u22C5|\u00B7/g, "*")
      .replace(/\u00F7/g, "/")
      .replace(/\u00B2/g, "^2")
      .replace(/\u00B3/g, "^3")
      .replace(/\u221A/g, "sqrt")
      .replace(/\u03C0/g, "pi")
      .replace(/\u00B0/g, " deg ")
      .replace(/\*\*/g, "^")
      .trim();
  }

  // =========================================================================
  // 1. evaluateArithmetic(expr, opts) — Safe Recursive-Descent Math Parser
  // =========================================================================
  const MATH_CONSTANTS = {
    pi: Math.PI,
    e: Math.E,
  };

  const MATH_FUNCTIONS = {
    sqrt: { arity: 1, fn: (x) => (x < 0 ? NaN : Math.sqrt(x)) },
    abs: { arity: 1, fn: (x) => Math.abs(x) },
    sin: { arity: 1, trig: true, fn: (x) => Math.sin(x) },
    cos: { arity: 1, trig: true, fn: (x) => Math.cos(x) },
    tan: { arity: 1, trig: true, fn: (x) => Math.tan(x) },
    sind: { arity: 1, fn: (x) => Math.sin((x * Math.PI) / 180) },
    cosd: { arity: 1, fn: (x) => Math.cos((x * Math.PI) / 180) },
    tand: { arity: 1, fn: (x) => Math.tan((x * Math.PI) / 180) },
    log: { arity: 1, fn: (x) => (x <= 0 ? NaN : Math.log10(x)) },
    log10: { arity: 1, fn: (x) => (x <= 0 ? NaN : Math.log10(x)) },
    ln: { arity: 1, fn: (x) => (x <= 0 ? NaN : Math.log(x)) },
    floor: { arity: 1, fn: (x) => Math.floor(x) },
    ceil: { arity: 1, fn: (x) => Math.ceil(x) },
    round: { arity: 1, fn: (x) => Math.round(x) },
  };

  function tokenizeArithmetic(src) {
    const tokens = [];
    let i = 0;
    const len = src.length;
    while (i < len) {
      const ch = src[i];
      if (/\s/.test(ch)) {
        i++;
        continue;
      }
      if (/[0-9.]/.test(ch)) {
        let start = i;
        let seenDot = ch === ".";
        i++;
        while (i < len && (/[0-9]/.test(src[i]) || (!seenDot && src[i] === "."))) {
          if (src[i] === ".") seenDot = true;
          i++;
        }
        // Optional scientific notation like 1.5e-3 (only when followed by digits or +/-digits)
        if (i < len && (src[i] === "e" || src[i] === "E")) {
          const next = src[i + 1];
          const next2 = src[i + 2];
          if (/[0-9]/.test(next || "") || ((next === "+" || next === "-") && /[0-9]/.test(next2 || ""))) {
            i++;
            if (src[i] === "+" || src[i] === "-") i++;
            while (i < len && /[0-9]/.test(src[i])) i++;
          }
        }
        const raw = src.slice(start, i);
        const num = Number(raw);
        if (!Number.isFinite(num)) {
          throw new Error(`Invalid number '${raw}'`);
        }
        tokens.push({ type: "NUM", value: num, raw });
        continue;
      }
      if (/[a-zA-Z_]/.test(ch)) {
        let start = i;
        while (i < len && /[a-zA-Z0-9_]/.test(src[i])) i++;
        const ident = src.slice(start, i).toLowerCase();
        tokens.push({ type: "IDENT", value: ident, raw: ident });
        continue;
      }
      if ("+-*/^%(),".includes(ch)) {
        tokens.push({ type: ch === "(" ? "LPAREN" : ch === ")" ? "RPAREN" : ch === "," ? "COMMA" : "OP", value: ch, raw: ch });
        i++;
        continue;
      }
      throw new Error(`Unsupported character '${ch}'`);
    }

    // Insert implicit multiplication tokens (e.g., 2(3+4) -> 2*(3+4), 2pi -> 2*pi, (2)(3) -> (2)*(3))
    const expanded = [];
    for (let k = 0; k < tokens.length; k++) {
      const cur = tokens[k];
      if (cur.type === "IDENT" && (cur.value === "deg" || cur.value === "degrees" || cur.value === "degree")) {
        // Postfix degree conversion: X deg -> X * (pi / 180)
        expanded.push({ type: "OP", value: "*", raw: "*" });
        expanded.push({ type: "NUM", value: Math.PI / 180, raw: "(pi/180)" });
        continue;
      }
      if (cur.type === "IDENT" && (cur.value === "rad" || cur.value === "radians")) {
        continue;
      }
      if (expanded.length > 0) {
        const prev = expanded[expanded.length - 1];
        const prevIsVal = prev.type === "NUM" || prev.type === "RPAREN" || (prev.type === "IDENT" && Object.prototype.hasOwnProperty.call(MATH_CONSTANTS, prev.value));
        const curStartsVal = cur.type === "LPAREN" || cur.type === "IDENT" || cur.type === "NUM";
        if (prevIsVal && curStartsVal) {
          expanded.push({ type: "OP", value: "*", raw: "*" });
        }
      }
      expanded.push(cur);
    }
    return expanded;
  }

  function evaluateArithmetic(expr, opts) {
    const options = opts || {};
    const angleUnit = options.angleUnit === "deg" ? "deg" : "rad";
    const original = String(expr == null ? "" : expr).trim();
    if (!original) {
      return { ok: false, expression: original, value: null, formatted: "", steps: [], error: "Empty expression" };
    }

    const normalized = normalizeMathText(original);
    // Reject obvious assignments or equations (let solveLinearOrQuadratic handle those)
    if (normalized.includes("=")) {
      return { ok: false, expression: original, value: null, formatted: "", steps: [], error: "Contains '=' (use equation solver)" };
    }

    let tokens;
    try {
      tokens = tokenizeArithmetic(normalized);
    } catch (err) {
      return { ok: false, expression: original, value: null, formatted: "", steps: [], error: err.message };
    }
    if (!tokens.length) {
      return { ok: false, expression: original, value: null, formatted: "", steps: [], error: "No tokens parsed" };
    }

    const steps = [`Parse expression: ${normalized}`];
    let pos = 0;

    function peek() {
      return tokens[pos] || null;
    }
    function consume() {
      return tokens[pos++];
    }

    function parseExpr() {
      let left = parseTerm();
      while (peek() && peek().type === "OP" && (peek().value === "+" || peek().value === "-")) {
        const op = consume().value;
        const right = parseTerm();
        const res = op === "+" ? left + right : left - right;
        steps.push(`${formatNumber(left)} ${op} ${formatNumber(right)} = ${formatNumber(res)}`);
        left = res;
      }
      return left;
    }

    function parseTerm() {
      let left = parseUnary();
      while (peek() && peek().type === "OP" && (peek().value === "*" || peek().value === "/" || peek().value === "%")) {
        const op = consume().value;
        const right = parseUnary();
        if ((op === "/" || op === "%") && Math.abs(right) < 1e-15) {
          throw new Error("Division by zero");
        }
        const res = op === "*" ? left * right : op === "/" ? left / right : left % right;
        steps.push(`${formatNumber(left)} ${op} ${formatNumber(right)} = ${formatNumber(res)}`);
        left = res;
      }
      return left;
    }

    function parseUnary() {
      if (peek() && peek().type === "OP" && (peek().value === "+" || peek().value === "-")) {
        const op = consume().value;
        const val = parseUnary();
        return op === "-" ? -val : val;
      }
      return parsePower();
    }

    function parsePower() {
      const base = parsePrimary();
      if (peek() && peek().type === "OP" && peek().value === "^") {
        consume();
        const exp = parseUnary();
        const res = Math.pow(base, exp);
        if (!Number.isFinite(res)) {
          throw new Error(`Undefined power ${formatNumber(base)}^${formatNumber(exp)}`);
        }
        steps.push(`${formatNumber(base)}^${formatNumber(exp)} = ${formatNumber(res)}`);
        return res;
      }
      return base;
    }

    function parsePrimary() {
      const tok = peek();
      if (!tok) throw new Error("Unexpected end of expression");

      if (tok.type === "NUM") {
        consume();
        return tok.value;
      }

      if (tok.type === "LPAREN") {
        consume();
        const inner = parseExpr();
        if (!peek() || peek().type !== "RPAREN") {
          throw new Error("Missing closing parenthesis ')'");
        }
        consume();
        return inner;
      }

      if (tok.type === "IDENT") {
        consume();
        if (Object.prototype.hasOwnProperty.call(MATH_CONSTANTS, tok.value)) {
          return MATH_CONSTANTS[tok.value];
        }
        if (Object.prototype.hasOwnProperty.call(MATH_FUNCTIONS, tok.value)) {
          const spec = MATH_FUNCTIONS[tok.value];
          let arg;
          if (peek() && peek().type === "LPAREN") {
            consume();
            arg = parseExpr();
            if (!peek() || peek().type !== "RPAREN") {
              throw new Error(`Missing ')' after ${tok.value}(...)`);
            }
            consume();
          } else {
            // Allow `sqrt 16` or `sin 30`
            arg = parseUnary();
          }
          const evalArg = spec.trig && angleUnit === "deg" ? (arg * Math.PI) / 180 : arg;
          const res = spec.fn(evalArg);
          if (!Number.isFinite(res)) {
            throw new Error(`Domain error in ${tok.value}(${formatNumber(arg)})`);
          }
          const unitNote = spec.trig && angleUnit === "deg" ? " deg" : "";
          steps.push(`${tok.value}(${formatNumber(arg)}${unitNote}) = ${formatNumber(res)}`);
          return res;
        }
        throw new Error(`Unknown identifier '${tok.value}'`);
      }

      throw new Error(`Unexpected token '${tok.raw}'`);
    }

    try {
      const value = cleanZero(parseExpr());
      if (pos < tokens.length) {
        throw new Error(`Unexpected trailing token '${tokens[pos].raw}'`);
      }
      const formatted = formatNumber(value);
      steps.push(`Result = ${formatted}`);
      return {
        ok: true,
        expression: original,
        normalized,
        value,
        formatted,
        steps,
      };
    } catch (err) {
      return {
        ok: false,
        expression: original,
        normalized,
        value: null,
        formatted: "",
        steps,
        error: err.message,
      };
    }
  }

  // =========================================================================
  // 2. solveLinearOrQuadratic(text) — Symbolic Polynomial Solver (deg <= 2)
  // =========================================================================
  function polyAdd(p, q, sign) {
    const s = sign || 1;
    return { c2: p.c2 + s * q.c2, c1: p.c1 + s * q.c1, c0: p.c0 + s * q.c0 };
  }

  function polyMul(p, q) {
    // Reject degree > 2
    const c4 = p.c2 * q.c2;
    const c3 = p.c2 * q.c1 + p.c1 * q.c2;
    if (Math.abs(c4) > EPS || Math.abs(c3) > EPS) {
      throw new Error("Equation degree exceeds quadratic (degree > 2)");
    }
    return {
      c2: p.c2 * q.c0 + p.c1 * q.c1 + p.c0 * q.c2,
      c1: p.c1 * q.c0 + p.c0 * q.c1,
      c0: p.c0 * q.c0,
    };
  }

  function polyScale(p, k) {
    return { c2: p.c2 * k, c1: p.c1 * k, c0: p.c0 * k };
  }

  function parsePolyExpression(sideStr, variable) {
    const tokens = [];
    let i = 0;
    const len = sideStr.length;
    while (i < len) {
      const ch = sideStr[i];
      if (/\s/.test(ch)) {
        i++;
        continue;
      }
      if (/[0-9.]/.test(ch)) {
        let s = i;
        while (i < len && /[0-9.]/.test(sideStr[i])) i++;
        const num = Number(sideStr.slice(s, i));
        if (!Number.isFinite(num)) throw new Error("Invalid coefficient");
        tokens.push({ type: "NUM", value: num });
        continue;
      }
      if (ch.toLowerCase() === variable) {
        tokens.push({ type: "VAR", value: variable });
        i++;
        continue;
      }
      if ("+-*/^()".includes(ch)) {
        tokens.push({ type: ch === "(" ? "LPAREN" : ch === ")" ? "RPAREN" : "OP", value: ch });
        i++;
        continue;
      }
      throw new Error(`Unexpected symbol '${ch}' in equation`);
    }

    // Implicit multiplication: 2x -> 2*x, x(x+1) -> x*(x+1), 2(x+3) -> 2*(x+3), (x-1)(x-2) -> (x-1)*(x-2)
    const exp = [];
    for (const tok of tokens) {
      if (exp.length > 0) {
        const prev = exp[exp.length - 1];
        const prevVal = prev.type === "NUM" || prev.type === "VAR" || prev.type === "RPAREN";
        const curVal = tok.type === "VAR" || tok.type === "LPAREN" || tok.type === "NUM";
        if (prevVal && curVal) {
          exp.push({ type: "OP", value: "*" });
        }
      }
      exp.push(tok);
    }

    let pos = 0;
    const peek = () => exp[pos] || null;
    const next = () => exp[pos++];

    function pExpr() {
      let left = pTerm();
      while (peek() && peek().type === "OP" && (peek().value === "+" || peek().value === "-")) {
        const op = next().value;
        const right = pTerm();
        left = polyAdd(left, right, op === "+" ? 1 : -1);
      }
      return left;
    }

    function pTerm() {
      let left = pUnary();
      while (peek() && peek().type === "OP" && (peek().value === "*" || peek().value === "/")) {
        const op = next().value;
        const right = pUnary();
        if (op === "*") {
          left = polyMul(left, right);
        } else {
          if (Math.abs(right.c2) > EPS || Math.abs(right.c1) > EPS || Math.abs(right.c0) < EPS) {
            throw new Error("Only division by non-zero constants is supported");
          }
          left = polyScale(left, 1 / right.c0);
        }
      }
      return left;
    }

    function pUnary() {
      if (peek() && peek().type === "OP" && (peek().value === "+" || peek().value === "-")) {
        const op = next().value;
        const val = pUnary();
        return op === "-" ? polyScale(val, -1) : val;
      }
      return pPower();
    }

    function pPower() {
      const base = pPrimary();
      if (peek() && peek().type === "OP" && peek().value === "^") {
        next();
        const exponent = pUnary();
        if (Math.abs(exponent.c2) > EPS || Math.abs(exponent.c1) > EPS) {
          throw new Error("Variable exponents are not polynomial");
        }
        const n = Math.round(exponent.c0);
        if (Math.abs(exponent.c0 - n) > EPS || n < 0 || n > 2) {
          throw new Error("Only integer exponents 0, 1, or 2 are supported");
        }
        if (n === 0) return { c2: 0, c1: 0, c0: 1 };
        if (n === 1) return base;
        return polyMul(base, base);
      }
      return base;
    }

    function pPrimary() {
      const tok = peek();
      if (!tok) throw new Error("Unexpected end of equation");
      if (tok.type === "NUM") {
        next();
        return { c2: 0, c1: 0, c0: tok.value };
      }
      if (tok.type === "VAR") {
        next();
        return { c2: 0, c1: 1, c0: 0 };
      }
      if (tok.type === "LPAREN") {
        next();
        const inner = pExpr();
        if (!peek() || peek().type !== "RPAREN") throw new Error("Unbalanced '('");
        next();
        return inner;
      }
      throw new Error(`Unexpected token '${tok.value}'`);
    }

    const result = pExpr();
    if (pos < exp.length) throw new Error("Unexpected trailing characters in equation");
    return result;
  }

  function extractEquationCandidate(text) {
    const norm = normalizeMathText(text);
    // Reject chemical arrows or formula equations with multiple letters like F = ma, V = IR
    if (/->|-->|=>|→|⟶|⇌/.test(norm)) return null;
    // Match candidate equation chunk around '='
    const m = norm.match(/([0-9a-zA-Z\s.+\-*/^()]+\s*=\s*[0-9a-zA-Z\s.+\-*/^()]+)/);
    if (!m) return null;
    let eq = m[1].trim();
    // Strip leading multi-letter prose words before the equation starts
    const rawParts = eq.split("=");
    if (rawParts.length !== 2) return null;
    let lhsRaw = rawParts[0].trim();
    let rhsRaw = rawParts[1].trim();
    // Keep only the math tail after the last multi-letter English word on LHS
    lhsRaw = lhsRaw.replace(/^.*\b[a-zA-Z]{2,}\b[\s:,-]*/, "").trim();
    // Strip trailing prose starting at the first multi-letter word on RHS
    rhsRaw = rhsRaw.replace(/\s+\b[a-zA-Z]{2,}\b.*$/, "").replace(/[?.!,;:]+$/, "").trim();
    eq = `${lhsRaw} = ${rhsRaw}`;

    // Must have exactly one '='
    const parts = eq.split("=");
    if (parts.length !== 2 || !parts[0].trim() || !parts[1].trim()) return null;

    // Identify unique single-letter variables (ignore words of 2+ letters)
    const words = eq.match(/[a-zA-Z]+/g) || [];
    if (words.some((w) => w.length > 1)) return null;
    const uniqueVars = [...new Set(words.map((w) => w.toLowerCase()))];
    if (uniqueVars.length !== 1) return null;

    return { equation: eq, lhs: parts[0].trim(), rhs: parts[1].trim(), variable: uniqueVars[0] };
  }

  function formatPolynomialStandard(a, b, c, v) {
    const terms = [];
    if (Math.abs(a) > EPS) {
      const coeff = Math.abs(a - 1) < EPS ? "" : Math.abs(a + 1) < EPS ? "-" : formatNumber(a);
      terms.push(`${coeff}${v}^2`);
    }
    if (Math.abs(b) > EPS) {
      const absB = Math.abs(b);
      const coeff = Math.abs(absB - 1) < EPS ? "" : formatNumber(absB);
      if (terms.length === 0) {
        terms.push(`${b < 0 ? "-" : ""}${coeff}${v}`);
      } else {
        terms.push(`${b < 0 ? " - " : " + "}${coeff}${v}`);
      }
    }
    if (Math.abs(c) > EPS || terms.length === 0) {
      if (terms.length === 0) {
        terms.push(formatNumber(c));
      } else {
        terms.push(`${c < 0 ? " - " : " + "}${formatNumber(Math.abs(c))}`);
      }
    }
    return `${terms.join("")} = 0`;
  }

  function solveLinearOrQuadratic(text) {
    const candidate = extractEquationCandidate(text);
    if (!candidate) {
      return { ok: false, error: "No single-variable linear or quadratic equation detected" };
    }

    let lhsPoly, rhsPoly;
    try {
      lhsPoly = parsePolyExpression(candidate.lhs, candidate.variable);
      rhsPoly = parsePolyExpression(candidate.rhs, candidate.variable);
    } catch (err) {
      return { ok: false, equation: candidate.equation, error: err.message };
    }

    const v = candidate.variable;
    const a = cleanZero(lhsPoly.c2 - rhsPoly.c2);
    const b = cleanZero(lhsPoly.c1 - rhsPoly.c1);
    const c = cleanZero(lhsPoly.c0 - rhsPoly.c0);
    const standardForm = formatPolynomialStandard(a, b, c, v);
    const steps = [
      `Original equation: ${candidate.equation}`,
      `Move all terms to LHS (standard form): ${standardForm}`,
    ];

    // Linear case: a = 0
    if (Math.abs(a) < EPS) {
      if (Math.abs(b) < EPS) {
        const infinite = Math.abs(c) < EPS;
        steps.push(infinite ? "0 = 0 holds for all real numbers (infinitely many solutions)." : `${formatNumber(c)} = 0 is a contradiction (no solution).`);
        return {
          ok: true,
          type: "degenerate",
          variable: v,
          equation: candidate.equation,
          standardForm,
          coefficients: { a: 0, b: 0, c },
          discriminant: null,
          nature: infinite ? "infinite_solutions" : "no_solution",
          roots: [],
          formattedRoots: infinite ? "All real numbers" : "No solution",
          steps,
        };
      }
      const root = cleanZero(-c / b);
      const frac = toExactFraction(root);
      const rootStr = frac && frac.includes("/") ? `${frac} (${formatNumber(root)})` : formatNumber(root);
      steps.push(`Isolate ${v}: ${formatNumber(b)}${v} = ${formatNumber(-c)}`);
      steps.push(`Divide both sides by ${formatNumber(b)}: ${v} = ${formatNumber(-c)} / ${formatNumber(b)} = ${rootStr}`);
      return {
        ok: true,
        type: "linear",
        variable: v,
        equation: candidate.equation,
        standardForm,
        coefficients: { a: 0, b, c },
        discriminant: null,
        nature: "unique_real",
        roots: [root],
        exactFractions: [frac || formatNumber(root)],
        formattedRoots: `${v} = ${rootStr}`,
        steps,
      };
    }

    // Quadratic case: ax^2 + bx + c = 0
    const D = cleanZero(b * b - 4 * a * c);
    steps.push(`Identify coefficients: a = ${formatNumber(a)}, b = ${formatNumber(b)}, c = ${formatNumber(c)}`);
    steps.push(`Compute discriminant: D = b^2 - 4ac = (${formatNumber(b)})^2 - 4(${formatNumber(a)})(${formatNumber(c)}) = ${formatNumber(D)}`);

    if (D > EPS) {
      const sqrtD = Math.sqrt(D);
      const r1 = cleanZero((-b + sqrtD) / (2 * a));
      const r2 = cleanZero((-b - sqrtD) / (2 * a));
      const f1 = toExactFraction(r1) || formatNumber(r1);
      const f2 = toExactFraction(r2) || formatNumber(r2);
      const fmt1 = f1.includes("/") ? `${f1} (${formatNumber(r1)})` : formatNumber(r1);
      const fmt2 = f2.includes("/") ? `${f2} (${formatNumber(r2)})` : formatNumber(r2);

      steps.push(`Since D > 0, there are two distinct real roots (√D = ${formatNumber(sqrtD)}).`);
      steps.push(`Apply quadratic formula: ${v} = (-b ± √D) / (2a) = (${formatNumber(-b)} ± ${formatNumber(sqrtD)}) / ${formatNumber(2 * a)}`);
      steps.push(`Roots: ${v}_1 = ${fmt1}, ${v}_2 = ${fmt2}`);

      return {
        ok: true,
        type: "quadratic",
        variable: v,
        equation: candidate.equation,
        standardForm,
        coefficients: { a, b, c },
        discriminant: D,
        nature: "two_distinct_real",
        roots: [r1, r2],
        exactFractions: [f1, f2],
        formattedRoots: `${v} = ${fmt1}, ${fmt2}`,
        steps,
      };
    }

    if (Math.abs(D) <= EPS) {
      const r = cleanZero(-b / (2 * a));
      const f = toExactFraction(r) || formatNumber(r);
      const fmt = f.includes("/") ? `${f} (${formatNumber(r)})` : formatNumber(r);
      steps.push("Since D = 0, there are two equal (repeated) real roots.");
      steps.push(`${v} = -b / (2a) = ${formatNumber(-b)} / ${formatNumber(2 * a)} = ${fmt}`);

      return {
        ok: true,
        type: "quadratic",
        variable: v,
        equation: candidate.equation,
        standardForm,
        coefficients: { a, b, c },
        discriminant: 0,
        nature: "equal_real",
        roots: [r, r],
        exactFractions: [f, f],
        formattedRoots: `${v} = ${fmt} (repeated root)`,
        steps,
      };
    }

    // Complex conjugate roots: D < 0
    const realPart = cleanZero(-b / (2 * a));
    const imagPart = cleanZero(Math.sqrt(-D) / (2 * Math.abs(a)));
    const rStr = formatNumber(realPart);
    const iStr = Math.abs(imagPart - 1) < EPS ? "" : formatNumber(imagPart);
    const c1 = Math.abs(realPart) < EPS ? `${iStr}i` : `${rStr} + ${iStr}i`;
    const c2 = Math.abs(realPart) < EPS ? `-${iStr}i` : `${rStr} - ${iStr}i`;

    steps.push(`Since D < 0 (D = ${formatNumber(D)}), there are no real roots — two complex conjugate roots exist.`);
    steps.push(`Roots: ${v} = ${c1} and ${v} = ${c2}`);

    return {
      ok: true,
      type: "quadratic",
      variable: v,
      equation: candidate.equation,
      standardForm,
      coefficients: { a, b, c },
      discriminant: D,
      nature: "complex_conjugate",
      roots: [
        { re: realPart, im: imagPart },
        { re: realPart, im: -imagPart },
      ],
      exactFractions: [c1, c2],
      formattedRoots: `${v} = ${c1}, ${c2}`,
      steps,
    };
  }

  // =========================================================================
  // 3. Chemical Formula Parser & 4. IUPAC Atomic Weights
  // =========================================================================
  const ATOMIC_WEIGHTS = {
    H: 1.008, He: 4.003, Li: 6.941, Be: 9.012, B: 10.81, C: 12.011, N: 14.007, O: 15.999,
    F: 18.998, Ne: 20.180, Na: 22.990, Mg: 24.305, Al: 26.982, Si: 28.085, P: 30.974, S: 32.06,
    Cl: 35.45, Ar: 39.948, K: 39.098, Ca: 40.078, Sc: 44.956, Ti: 47.867, V: 50.942, Cr: 51.996,
    Mn: 54.938, Fe: 55.845, Co: 58.933, Ni: 58.693, Cu: 63.546, Zn: 65.38, Ga: 69.723, Ge: 72.630,
    As: 74.922, Se: 78.971, Br: 79.904, Kr: 83.798,
    // Additional CBSE/ICSE Class 9–12 heavy elements
    Ag: 107.868, Sn: 118.710, I: 126.904, Ba: 137.327, Pt: 195.084, Au: 196.967, Hg: 200.592, Pb: 207.2, U: 238.029,
  };

  function stripFormulaNoise(raw) {
    return String(raw || "")
      .trim()
      // Strip physical states like (s), (l), (g), (aq) at end
      .replace(/\((?:s|l|g|aq)\)\s*$/i, "")
      // Strip ionic charges at end like 2+, 3-, +, -
      .replace(/\^?[0-9]*[+-]$/, "")
      .trim();
  }

  function parseChemicalFormula(formulaStr) {
    const cleaned = stripFormulaNoise(formulaStr);
    if (!cleaned) return null;

    // Support hydrates separated by · or . (e.g., CuSO4.5H2O)
    const parts = cleaned.split(/[·.]/);
    const totalCounts = {};

    for (const rawPart of parts) {
      const part = rawPart.trim();
      if (!part) return null;
      let mult = 1;
      let startIdx = 0;
      const leadNum = part.match(/^(\d+)/);
      if (leadNum) {
        mult = parseInt(leadNum[1], 10);
        startIdx = leadNum[1].length;
      }

      const stack = [{}];
      let i = startIdx;
      const len = part.length;
      while (i < len) {
        const ch = part[i];
        if (ch === "(" || ch === "[") {
          stack.push({});
          i++;
        } else if (ch === ")" || ch === "]") {
          if (stack.length <= 1) return null;
          i++;
          let numStr = "";
          while (i < len && /[0-9]/.test(part[i])) {
            numStr += part[i++];
          }
          const groupMult = numStr ? parseInt(numStr, 10) : 1;
          const group = stack.pop();
          const top = stack[stack.length - 1];
          for (const el of Object.keys(group)) {
            top[el] = (top[el] || 0) + group[el] * groupMult;
          }
        } else if (/[A-Z]/.test(ch)) {
          let sym = ch;
          i++;
          if (i < len && /[a-z]/.test(part[i])) {
            sym += part[i++];
          }
          if (!Object.prototype.hasOwnProperty.call(ATOMIC_WEIGHTS, sym)) {
            return null;
          }
          let numStr = "";
          while (i < len && /[0-9]/.test(part[i])) {
            numStr += part[i++];
          }
          const count = numStr ? parseInt(numStr, 10) : 1;
          const top = stack[stack.length - 1];
          top[sym] = (top[sym] || 0) + count;
        } else {
          return null;
        }
      }
      if (stack.length !== 1) return null;
      const parsed = stack[0];
      if (Object.keys(parsed).length === 0) return null;
      for (const el of Object.keys(parsed)) {
        totalCounts[el] = (totalCounts[el] || 0) + parsed[el] * mult;
      }
    }

    return Object.keys(totalCounts).length > 0 ? totalCounts : null;
  }

  // Exact BigInt Rational helpers for stoichiometry Gaussian elimination
  function biAbs(x) {
    return x < 0n ? -x : x;
  }
  function biGcd(a, b) {
    a = biAbs(a);
    b = biAbs(b);
    while (b !== 0n) {
      const t = a % b;
      a = b;
      b = t;
    }
    return a === 0n ? 1n : a;
  }
  function biLcm(a, b) {
    if (a === 0n || b === 0n) return 0n;
    return biAbs((a / biGcd(a, b)) * b);
  }
  function rat(n, d) {
    const num = typeof n === "bigint" ? n : BigInt(n);
    const den = typeof d === "bigint" ? d : BigInt(d == null ? 1 : d);
    if (den === 0n) throw new Error("Zero denominator");
    if (num === 0n) return { n: 0n, d: 1n };
    const sign = den < 0n ? -1n : 1n;
    const g = biGcd(num, den);
    return { n: (sign * num) / g, d: (sign * den) / g };
  }
  const rAdd = (a, b) => rat(a.n * b.d + b.n * a.d, a.d * b.d);
  const rSub = (a, b) => rat(a.n * b.d - b.n * a.d, a.d * b.d);
  const rMul = (a, b) => rat(a.n * b.n, a.d * b.d);
  const rDiv = (a, b) => rat(a.n * b.d, a.d * b.n);
  const rNeg = (a) => ({ n: -a.n, d: a.d });

  function rrefNullspace(intMatrix) {
    const rows = intMatrix.length;
    const cols = intMatrix[0].length;
    const M = intMatrix.map((row) => row.map((v) => rat(v, 1)));

    const pivotCols = [];
    let r = 0;
    for (let c = 0; c < cols && r < rows; c++) {
      let pivotRow = -1;
      for (let i = r; i < rows; i++) {
        if (M[i][c].n !== 0n) {
          pivotRow = i;
          break;
        }
      }
      if (pivotRow === -1) continue;
      if (pivotRow !== r) {
        const tmp = M[r];
        M[r] = M[pivotRow];
        M[pivotRow] = tmp;
      }
      const pv = M[r][c];
      for (let j = c; j < cols; j++) {
        M[r][j] = rDiv(M[r][j], pv);
      }
      for (let i = 0; i < rows; i++) {
        if (i === r || M[i][c].n === 0n) continue;
        const factor = M[i][c];
        for (let j = c; j < cols; j++) {
          M[i][j] = rSub(M[i][j], rMul(factor, M[r][j]));
        }
      }
      pivotCols.push(c);
      r++;
    }

    const pivotSet = new Set(pivotCols);
    const freeCols = [];
    for (let c = 0; c < cols; c++) {
      if (!pivotSet.has(c)) freeCols.push(c);
    }

    const basis = [];
    for (const fc of freeCols) {
      const vec = Array.from({ length: cols }, () => rat(0, 1));
      vec[fc] = rat(1, 1);
      for (let rowIdx = 0; rowIdx < pivotCols.length; rowIdx++) {
        const pc = pivotCols[rowIdx];
        vec[pc] = rNeg(M[rowIdx][fc]);
      }
      basis.push(vec);
    }
    return basis;
  }

  function scaleRationalVectorToInts(vec) {
    let lcmD = 1n;
    for (const q of vec) {
      lcmD = biLcm(lcmD, q.d);
    }
    const ints = vec.map((q) => (q.n * lcmD) / q.d);
    let g = 0n;
    for (const x of ints) {
      if (x !== 0n) g = g === 0n ? biAbs(x) : biGcd(g, x);
    }
    if (g === 0n) return null;
    const reduced = ints.map((x) => x / g);
    if (reduced.every((x) => x > 0n)) {
      return reduced.map((x) => Number(x));
    }
    if (reduced.every((x) => x < 0n)) {
      return reduced.map((x) => Number(-x));
    }
    return null;
  }

  function extractChemicalReaction(text) {
    const raw = String(text || "").trim();
    const arrowMatch = raw.match(/(?:-->|->|=>|→|⟶|⇌)/);
    if (!arrowMatch) return null;

    // Strip leading prompt words before the reaction
    const idx = arrowMatch.index;
    let leftRaw = raw.slice(0, idx);
    let rightRaw = raw.slice(idx + arrowMatch[0].length);

    // Take the tail of leftRaw that looks like chemical species separated by '+'
    leftRaw = leftRaw.replace(/^.*?(?:balance|equation|reaction|of|:)\s+/i, "").trim();
    // Trim trailing prose after the last chemical species on rightRaw
    rightRaw = rightRaw.replace(/\s+(?:please|and|in|using|step|with|explain|show|balance)\b.*$/i, "").trim();
    rightRaw = rightRaw.replace(/[?.!,;:]+$/, "").trim();

    const parseSide = (sideStr) => {
      const pieces = sideStr.split("+").map((s) => s.trim()).filter(Boolean);
      const species = [];
      for (const piece of pieces) {
        // Strip leading coefficient if user passed e.g. "2H2" or "2 H2"
        const noCoeff = piece.replace(/^\d+\s*/, "").trim();
        const formulaClean = stripFormulaNoise(noCoeff);
        const atoms = parseChemicalFormula(formulaClean);
        if (!atoms) return null;
        species.push({ formula: formulaClean, atoms });
      }
      return species.length > 0 ? species : null;
    };

    const reactants = parseSide(leftRaw);
    const products = parseSide(rightRaw);
    if (!reactants || !products) return null;
    return { reactants, products, raw: `${reactants.map((r) => r.formula).join(" + ")} -> ${products.map((p) => p.formula).join(" + ")}` };
  }

  function balanceChemicalEquation(text) {
    const parsed = extractChemicalReaction(text);
    if (!parsed) {
      return { ok: false, error: "No valid chemical equation with '->' or '→' detected" };
    }

    const { reactants, products, raw } = parsed;
    const allSpecies = [...reactants, ...products];
    const elementSet = new Set();
    for (const sp of allSpecies) {
      for (const el of Object.keys(sp.atoms)) elementSet.add(el);
    }
    const elements = [...elementSet];

    // Check every element appears on both sides
    const rEls = new Set(reactants.flatMap((s) => Object.keys(s.atoms)));
    const pEls = new Set(products.flatMap((s) => Object.keys(s.atoms)));
    for (const el of elements) {
      if (!rEls.has(el) || !pEls.has(el)) {
        return {
          ok: false,
          raw,
          error: `Element '${el}' does not appear on both sides of the reaction`,
        };
      }
    }

    // Build element conservation matrix (reactants positive, products negative)
    const matrix = elements.map((el) => {
      const row = [];
      for (const r of reactants) row.push(r.atoms[el] || 0);
      for (const p of products) row.push(-(p.atoms[el] || 0));
      return row;
    });

    const basis = rrefNullspace(matrix);
    if (!basis.length) {
      return { ok: false, raw, error: "Equation cannot be balanced with positive integer coefficients" };
    }

    let coeffs = null;
    if (basis.length === 1) {
      coeffs = scaleRationalVectorToInts(basis[0]);
    } else if (basis.length === 2) {
      // Bounded positive combination search for 2D nullspace
      outer: for (let w1 = 1; w1 <= 8; w1++) {
        for (let w2 = 1; w2 <= 8; w2++) {
          const comb = basis[0].map((q, idx) => rAdd(rMul(rat(w1, 1), q), rMul(rat(w2, 1), basis[1][idx])));
          const cand = scaleRationalVectorToInts(comb);
          if (cand) {
            coeffs = cand;
            break outer;
          }
        }
      }
    }

    if (!coeffs) {
      return { ok: false, raw, error: "No strictly positive small-integer stoichiometric solution found" };
    }

    const rRes = reactants.map((r, i) => ({ formula: r.formula, coeff: coeffs[i] }));
    const pRes = products.map((p, i) => ({ formula: p.formula, coeff: coeffs[reactants.length + i] }));

    // Verify atom conservation
    const atomCheck = {};
    let allBalanced = true;
    for (const el of elements) {
      const lhsCount = reactants.reduce((acc, sp, idx) => acc + (sp.atoms[el] || 0) * coeffs[idx], 0);
      const rhsCount = products.reduce((acc, sp, idx) => acc + (sp.atoms[el] || 0) * coeffs[reactants.length + idx], 0);
      atomCheck[el] = { reactants: lhsCount, products: rhsCount, balanced: lhsCount === rhsCount };
      if (lhsCount !== rhsCount) allBalanced = false;
    }

    const fmtSide = (list) => list.map((s) => `${s.coeff === 1 ? "" : s.coeff}${s.formula}`).join(" + ");
    const balanced = `${fmtSide(rRes)} -> ${fmtSide(pRes)}`;

    const steps = [
      `Unbalanced skeleton: ${raw}`,
      `Elements conserved: ${elements.join(", ")}`,
      `Solve linear conservation system for smallest positive integer coefficients: [${coeffs.join(", ")}]`,
      `Balanced equation: ${balanced}`,
      `Atom verification: ${elements.map((el) => `${el}: ${atomCheck[el].reactants} = ${atomCheck[el].products}`).join(", ")}`,
    ];

    return {
      ok: allBalanced,
      raw,
      balanced,
      reactants: rRes,
      products: pRes,
      coefficients: coeffs,
      atomCheck,
      steps,
    };
  }

  // =========================================================================
  // 4. computeMolarMass(formula)
  // =========================================================================
  function extractFormulaCandidate(text) {
    const raw = String(text || "").trim();
    // Direct formula check first
    if (parseChemicalFormula(raw)) return stripFormulaNoise(raw);

    // Search for chemical formula tokens in a sentence (e.g. "molar mass of H2SO4")
    const afterOf = raw.match(/(?:molar\s+mass|molecular\s+mass|formula\s+mass|molecular\s+weight)\s+(?:of\s+)?([A-Za-z0-9()\[\]·.]+)/i);
    if (afterOf && parseChemicalFormula(afterOf[1])) {
      return stripFormulaNoise(afterOf[1]);
    }

    // Fallback: scan tokens containing digits or uppercase-lowercase chemical patterns
    const tokens = raw.split(/[\s,?;:]+/);
    for (const tok of tokens) {
      const clean = tok.replace(/^[("']+|[)"'.?!]+$/g, "");
      if (/[A-Z]/.test(clean) && (/[0-9()]/.test(clean) || /^[A-Z][a-z]?[A-Z]/.test(clean))) {
        if (parseChemicalFormula(clean)) return stripFormulaNoise(clean);
      }
    }
    return null;
  }

  function computeMolarMass(formulaInput) {
    const formula = extractFormulaCandidate(formulaInput);
    if (!formula) {
      return { ok: false, formula: String(formulaInput || ""), error: "Could not parse a valid chemical formula" };
    }
    const atoms = parseChemicalFormula(formula);
    if (!atoms) {
      return { ok: false, formula, error: "Unsupported element or invalid formula syntax" };
    }

    const breakdown = [];
    let total = 0;
    const steps = [`Formula: ${formula}`];
    for (const el of Object.keys(atoms)) {
      const count = atoms[el];
      const aw = ATOMIC_WEIGHTS[el];
      const sub = count * aw;
      total += sub;
      breakdown.push({ element: el, count, atomicWeight: aw, subtotal: Number(sub.toFixed(4)) });
      steps.push(`${el}: ${count} × ${aw} = ${sub.toFixed(3)} g/mol`);
    }
    const molarMass = Number(total.toFixed(3));
    const roundedMolarMass = Number(total.toFixed(2));
    steps.push(`Total Molar Mass of ${formula} = ${roundedMolarMass} g/mol (exact IUPAC: ${molarMass} g/mol)`);

    return {
      ok: true,
      formula,
      molarMass,
      roundedMolarMass,
      unit: "g/mol",
      breakdown,
      steps,
    };
  }

  // =========================================================================
  // 5. checkPhysicsFormula(text)
  // =========================================================================
  function parsePhysicsQuantities(text) {
    const src = String(text || "");
    const known = {};
    const conversions = [];

    // Helper to record quantity with unit normalization to SI
    function record(sym, rawVal, rawUnit) {
      const val = Number(rawVal);
      if (!Number.isFinite(val)) return;
      const u = (rawUnit || "").trim().toLowerCase().replace(/\s+/g, "");
      let siVal = val;
      let siUnit = "";
      let convNote = null;

      if (sym === "m") {
        siUnit = "kg";
        if (u === "g" || u === "gram" || u === "grams") {
          siVal = val / 1000;
          convNote = `m = ${val} g = ${formatNumber(siVal)} kg`;
        }
      } else if (sym === "a" || sym === "g") {
        siUnit = "m/s^2";
      } else if (sym === "F") {
        siUnit = "N";
        if (u === "kn") {
          siVal = val * 1000;
          convNote = `F = ${val} kN = ${formatNumber(siVal)} N`;
        }
      } else if (sym === "u" || sym === "v") {
        siUnit = "m/s";
        if (u === "km/h" || u === "kmph" || u === "km/hr") {
          siVal = (val * 5) / 18;
          convNote = `${sym} = ${val} km/h = ${formatNumber(siVal)} m/s`;
        } else if (u === "cm") {
          // Optics distance u or v in cm
          siUnit = "cm";
        }
      } else if (sym === "t") {
        siUnit = "s";
        if (u === "min" || u === "mins" || u === "minute" || u === "minutes") {
          siVal = val * 60;
          convNote = `t = ${val} min = ${formatNumber(siVal)} s`;
        } else if (u === "h" || u === "hr" || u === "hour" || u === "hours") {
          siVal = val * 3600;
          convNote = `t = ${val} h = ${formatNumber(siVal)} s`;
        }
      } else if (sym === "s" || sym === "h" || sym === "lambda" || sym === "f_len" || sym === "u_opt" || sym === "v_opt") {
        const displaySym = sym === "f_len" ? "f" : sym === "u_opt" ? "u" : sym === "v_opt" ? "v" : sym;
        siUnit = "m";
        if (u === "cm") {
          siVal = val / 100;
          convNote = `${displaySym} = ${val} cm = ${formatNumber(siVal)} m`;
        } else if (u === "km") {
          siVal = val * 1000;
          convNote = `${displaySym} = ${val} km = ${formatNumber(siVal)} m`;
        } else if (u === "mm") {
          siVal = val / 1000;
          convNote = `${displaySym} = ${val} mm = ${formatNumber(siVal)} m`;
        }
      } else if (sym === "V") {
        siUnit = "V";
      } else if (sym === "I") {
        siUnit = "A";
        if (u === "ma") {
          siVal = val / 1000;
          convNote = `I = ${val} mA = ${formatNumber(siVal)} A`;
        }
      } else if (sym === "R") {
        siUnit = "Ω";
        if (u === "kohm" || u === "kΩ") {
          siVal = val * 1000;
          convNote = `R = ${val} kΩ = ${formatNumber(siVal)} Ω`;
        }
      } else if (sym === "P") {
        siUnit = "W";
        if (u === "kw") {
          siVal = val * 1000;
          convNote = `P = ${val} kW = ${formatNumber(siVal)} W`;
        }
      } else if (sym === "KE" || sym === "PE") {
        siUnit = "J";
        if (u === "kj") {
          siVal = val * 1000;
          convNote = `${sym} = ${val} kJ = ${formatNumber(siVal)} J`;
        }
      } else if (sym === "freq") {
        siUnit = "Hz";
        if (u === "khz") {
          siVal = val * 1000;
          convNote = `f = ${val} kHz = ${formatNumber(siVal)} Hz`;
        }
      }

      known[sym] = { value: siVal, rawValue: val, rawUnit: rawUnit || siUnit, unit: siUnit };
      if (convNote) conversions.push(convNote);
    }

    const patterns = [
      { sym: "m", re: /\b(?:mass|m)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kg|g|grams?)?\b/i },
      { sym: "a", re: /\b(?:acceleration|a)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(m\/s\^?2|m\/s²|ms-2)?\b/i },
      { sym: "F", re: /\b(?:force|F)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kN|N|newtons?)?\b/i },
      { sym: "u", re: /\b(?:initial\s+velocity|u)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(m\/s|km\/h|kmph|cm|m)?\b/i },
      { sym: "v", re: /\b(?:final\s+velocity|velocity|speed|v)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(m\/s|km\/h|kmph|cm|m)?\b/i },
      { sym: "t", re: /\b(?:time|t)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(s|sec|seconds?|min|mins|minutes?|h|hr|hours?)?\b/i },
      { sym: "s", re: /\b(?:displacement|distance|s)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(km|m|cm|mm)?\b/i },
      { sym: "V", re: /\b(?:voltage|potential\s+difference|V)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(V|volts?)?\b/i },
      { sym: "I", re: /\b(?:current|I)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(mA|A|amps?|amperes?)?\b/i },
      { sym: "R", re: /\b(?:resistance|R)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kΩ|kohm|Ω|ohms?)?\b/i },
      { sym: "P", re: /\b(?:power|P)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kW|W|watts?)?\b/i },
      { sym: "h", re: /\b(?:height|h)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(km|m|cm|mm)?\b/i },
      { sym: "g", re: /\b(?:gravity|g)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(m\/s\^?2|m\/s²)?\b/i },
      { sym: "KE", re: /\b(?:kinetic\s+energy|KE)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kJ|J|joules?)?\b/i },
      { sym: "PE", re: /\b(?:potential\s+energy|PE)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kJ|J|joules?)?\b/i },
      { sym: "freq", re: /\b(?:frequency|f)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(kHz|Hz)\b/i },
      { sym: "lambda", re: /\b(?:wavelength|lambda|λ)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(km|m|cm|mm)?\b/i },
      { sym: "f_len", re: /\b(?:focal\s+length|f)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(cm|m)\b/i },
      { sym: "u_opt", re: /\b(?:object\s+distance|u)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(cm|m)\b/i },
      { sym: "v_opt", re: /\b(?:image\s+distance|v)\s*(?:=|of|is)?\s*([-+]?\d+(?:\.\d+)?)\s*(cm|m)\b/i },
    ];

    for (const p of patterns) {
      // Avoid case-insensitive false matches on single-letter symbols inside words like "I" or "a"
      // Require '=' or explicit unit or full word for single-letter symbols
      const m = src.match(p.re);
      if (m) {
        const matchedStr = m[0];
        const isSingleLetter = /^[a-zA-Z]\s/.test(matchedStr) && !matchedStr.includes("=");
        const hasUnit = Boolean(m[2]);
        if (isSingleLetter && !hasUnit) continue;
        record(p.sym, m[1], m[2]);
      }
    }

    return { known, conversions };
  }

  function checkPhysicsFormula(text) {
    const src = String(text || "");
    const lower = src.toLowerCase();
    const { known, conversions } = parsePhysicsQuantities(src);
    const steps = [...conversions];

    // 1. Thin Lens Formula: 1/f = 1/v - 1/u
    if (/lens|focal\s+length|1\/f\s*=\s*1\/v\s*-\s*1\/u/i.test(src)) {
      const f = known.f_len ? known.f_len.value : null;
      const u = known.u_opt ? known.u_opt.value : null;
      const v = known.v_opt ? known.v_opt.value : null;
      if (u != null && f != null && v == null && Math.abs(f) > EPS && Math.abs(u) > EPS) {
        const invV = 1 / f + 1 / u;
        const vVal = Math.abs(invV) > EPS ? 1 / invV : Infinity;
        steps.push("Formula: 1/f = 1/v - 1/u => 1/v = 1/f + 1/u");
        steps.push(`1/v = 1/${formatNumber(f)} + 1/${formatNumber(u)} = ${formatNumber(invV)} m^-1`);
        steps.push(`v = ${formatNumber(vVal)} m (${formatNumber(vVal * 100)} cm)`);
        return {
          ok: true,
          formulaName: "Thin Lens Formula",
          formula: "1/f = 1/v - 1/u",
          knowns: { f: known.f_len, u: known.u_opt },
          unknown: { symbol: "v", name: "Image distance", value: vVal, unit: "m", formatted: `${formatNumber(vVal)} m` },
          unitCheck: "SI consistent (m^-1 = m^-1 - m^-1)",
          steps,
        };
      }
      if (u != null && v != null && f == null && Math.abs(v) > EPS && Math.abs(u) > EPS) {
        const invF = 1 / v - 1 / u;
        const fVal = Math.abs(invF) > EPS ? 1 / invF : Infinity;
        steps.push("Formula: 1/f = 1/v - 1/u");
        steps.push(`1/f = 1/${formatNumber(v)} - 1/${formatNumber(u)} = ${formatNumber(invF)} m^-1`);
        steps.push(`f = ${formatNumber(fVal)} m (${formatNumber(fVal * 100)} cm)`);
        return {
          ok: true,
          formulaName: "Thin Lens Formula",
          formula: "1/f = 1/v - 1/u",
          knowns: { u: known.u_opt, v: known.v_opt },
          unknown: { symbol: "f", name: "Focal length", value: fVal, unit: "m", formatted: `${formatNumber(fVal)} m` },
          unitCheck: "SI consistent (m^-1 = m^-1 - m^-1)",
          steps,
        };
      }
    }

    // 2. Wave equation: v = f * lambda
    if ((known.freq && known.lambda) || (known.v && known.freq && /wavelength|lambda|λ|wave/i.test(lower)) || (known.v && known.lambda && /frequency|wave/i.test(lower))) {
      if (known.freq && known.lambda && !known.v) {
        const vVal = known.freq.value * known.lambda.value;
        steps.push("Formula: v = f × λ");
        steps.push(`v = ${formatNumber(known.freq.value)} Hz × ${formatNumber(known.lambda.value)} m = ${formatNumber(vVal)} m/s`);
        return {
          ok: true,
          formulaName: "Wave Equation",
          formula: "v = f * λ",
          knowns: { f: known.freq, lambda: known.lambda },
          unknown: { symbol: "v", name: "Wave speed", value: vVal, unit: "m/s", formatted: `${formatNumber(vVal)} m/s` },
          unitCheck: "SI consistent (Hz × m = s^-1 × m = m/s)",
          steps,
        };
      }
      if (known.v && known.freq && !known.lambda && Math.abs(known.freq.value) > EPS) {
        const lam = known.v.value / known.freq.value;
        steps.push("Formula: λ = v / f");
        steps.push(`λ = ${formatNumber(known.v.value)} / ${formatNumber(known.freq.value)} = ${formatNumber(lam)} m`);
        return {
          ok: true,
          formulaName: "Wave Equation",
          formula: "v = f * λ",
          knowns: { v: known.v, f: known.freq },
          unknown: { symbol: "λ", name: "Wavelength", value: lam, unit: "m", formatted: `${formatNumber(lam)} m` },
          unitCheck: "SI consistent ((m/s) / s^-1 = m)",
          steps,
        };
      }
      if (known.v && known.lambda && !known.freq && Math.abs(known.lambda.value) > EPS) {
        const freq = known.v.value / known.lambda.value;
        steps.push("Formula: f = v / λ");
        steps.push(`f = ${formatNumber(known.v.value)} / ${formatNumber(known.lambda.value)} = ${formatNumber(freq)} Hz`);
        return {
          ok: true,
          formulaName: "Wave Equation",
          formula: "v = f * λ",
          knowns: { v: known.v, lambda: known.lambda },
          unknown: { symbol: "f", name: "Frequency", value: freq, unit: "Hz", formatted: `${formatNumber(freq)} Hz` },
          unitCheck: "SI consistent ((m/s) / m = s^-1 = Hz)",
          steps,
        };
      }
    }

    // 3. Kinetic Energy: KE = 0.5 * m * v^2
    if (/kinetic\s+energy|\bke\b/i.test(src) && known.m && known.v) {
      const ke = 0.5 * known.m.value * known.v.value * known.v.value;
      steps.push("Formula: KE = 1/2 × m × v^2");
      steps.push(`KE = 0.5 × ${formatNumber(known.m.value)} kg × (${formatNumber(known.v.value)} m/s)^2 = ${formatNumber(ke)} J`);
      return {
        ok: true,
        formulaName: "Kinetic Energy",
        formula: "KE = 0.5 * m * v^2",
        knowns: { m: known.m, v: known.v },
        unknown: { symbol: "KE", name: "Kinetic Energy", value: ke, unit: "J", formatted: `${formatNumber(ke)} J` },
        unitCheck: "SI consistent (kg × m^2/s^2 = J)",
        steps,
      };
    }

    // 4. Potential Energy: PE = m * g * h
    if ((/potential\s+energy|\bpe\b/i.test(src) || (known.m && known.h)) && known.m && known.h) {
      const gVal = known.g ? known.g.value : 9.8;
      const pe = known.m.value * gVal * known.h.value;
      steps.push(`Formula: PE = m × g × h (using g = ${formatNumber(gVal)} m/s^2)`);
      steps.push(`PE = ${formatNumber(known.m.value)} kg × ${formatNumber(gVal)} m/s^2 × ${formatNumber(known.h.value)} m = ${formatNumber(pe)} J`);
      return {
        ok: true,
        formulaName: "Gravitational Potential Energy",
        formula: "PE = m * g * h",
        knowns: { m: known.m, g: { value: gVal, unit: "m/s^2" }, h: known.h },
        unknown: { symbol: "PE", name: "Potential Energy", value: pe, unit: "J", formatted: `${formatNumber(pe)} J` },
        unitCheck: "SI consistent (kg × m/s^2 × m = J)",
        steps,
      };
    }

    // 5. Electrical Power: P = V * I
    if ((/power|\bp\s*=\s*vi\b/i.test(src) && known.V && known.I) || (known.P && known.V && !known.I) || (known.P && known.I && !known.V)) {
      if (known.V && known.I && !known.P) {
        const pVal = known.V.value * known.I.value;
        steps.push("Formula: P = V × I");
        steps.push(`P = ${formatNumber(known.V.value)} V × ${formatNumber(known.I.value)} A = ${formatNumber(pVal)} W`);
        return {
          ok: true,
          formulaName: "Electrical Power",
          formula: "P = V * I",
          knowns: { V: known.V, I: known.I },
          unknown: { symbol: "P", name: "Electrical Power", value: pVal, unit: "W", formatted: `${formatNumber(pVal)} W` },
          unitCheck: "SI consistent (V × A = J/C × C/s = J/s = W)",
          steps,
        };
      }
      if (known.P && known.V && !known.I && Math.abs(known.V.value) > EPS) {
        const iVal = known.P.value / known.V.value;
        steps.push("Formula: I = P / V");
        steps.push(`I = ${formatNumber(known.P.value)} W / ${formatNumber(known.V.value)} V = ${formatNumber(iVal)} A`);
        return {
          ok: true,
          formulaName: "Electrical Power",
          formula: "P = V * I",
          knowns: { P: known.P, V: known.V },
          unknown: { symbol: "I", name: "Current", value: iVal, unit: "A", formatted: `${formatNumber(iVal)} A` },
          unitCheck: "SI consistent (W / V = A)",
          steps,
        };
      }
    }

    // 6. Ohm's Law: V = I * R
    if ((known.I && known.R) || (known.V && known.R) || (known.V && known.I)) {
      if (known.I && known.R && !known.V) {
        const vVal = known.I.value * known.R.value;
        steps.push("Formula (Ohm's Law): V = I × R");
        steps.push(`V = ${formatNumber(known.I.value)} A × ${formatNumber(known.R.value)} Ω = ${formatNumber(vVal)} V`);
        return {
          ok: true,
          formulaName: "Ohm's Law",
          formula: "V = I * R",
          knowns: { I: known.I, R: known.R },
          unknown: { symbol: "V", name: "Potential Difference", value: vVal, unit: "V", formatted: `${formatNumber(vVal)} V` },
          unitCheck: "SI consistent (A × Ω = V)",
          steps,
        };
      }
      if (known.V && known.R && !known.I && Math.abs(known.R.value) > EPS) {
        const iVal = known.V.value / known.R.value;
        steps.push("Formula (Ohm's Law): I = V / R");
        steps.push(`I = ${formatNumber(known.V.value)} V / ${formatNumber(known.R.value)} Ω = ${formatNumber(iVal)} A`);
        return {
          ok: true,
          formulaName: "Ohm's Law",
          formula: "V = I * R",
          knowns: { V: known.V, R: known.R },
          unknown: { symbol: "I", name: "Electric Current", value: iVal, unit: "A", formatted: `${formatNumber(iVal)} A` },
          unitCheck: "SI consistent (V / Ω = A)",
          steps,
        };
      }
      if (known.V && known.I && !known.R && Math.abs(known.I.value) > EPS) {
        const rVal = known.V.value / known.I.value;
        steps.push("Formula (Ohm's Law): R = V / I");
        steps.push(`R = ${formatNumber(known.V.value)} V / ${formatNumber(known.I.value)} A = ${formatNumber(rVal)} Ω`);
        return {
          ok: true,
          formulaName: "Ohm's Law",
          formula: "V = I * R",
          knowns: { V: known.V, I: known.I },
          unknown: { symbol: "R", name: "Resistance", value: rVal, unit: "Ω", formatted: `${formatNumber(rVal)} Ω` },
          unitCheck: "SI consistent (V / A = Ω)",
          steps,
        };
      }
    }

    // 7. Newton's Second Law: F = m * a
    if ((known.m && known.a) || (known.F && known.m) || (known.F && known.a)) {
      if (known.m && known.a && !known.F) {
        const fVal = known.m.value * known.a.value;
        steps.push("Formula (Newton's 2nd Law): F = m × a");
        steps.push(`F = ${formatNumber(known.m.value)} kg × ${formatNumber(known.a.value)} m/s^2 = ${formatNumber(fVal)} N`);
        return {
          ok: true,
          formulaName: "Newton's Second Law of Motion",
          formula: "F = m * a",
          knowns: { m: known.m, a: known.a },
          unknown: { symbol: "F", name: "Force", value: fVal, unit: "N", formatted: `${formatNumber(fVal)} N` },
          unitCheck: "SI consistent (kg × m/s^2 = N)",
          steps,
        };
      }
      if (known.F && known.m && !known.a && Math.abs(known.m.value) > EPS) {
        const aVal = known.F.value / known.m.value;
        steps.push("Formula (Newton's 2nd Law): a = F / m");
        steps.push(`a = ${formatNumber(known.F.value)} N / ${formatNumber(known.m.value)} kg = ${formatNumber(aVal)} m/s^2`);
        return {
          ok: true,
          formulaName: "Newton's Second Law of Motion",
          formula: "F = m * a",
          knowns: { F: known.F, m: known.m },
          unknown: { symbol: "a", name: "Acceleration", value: aVal, unit: "m/s^2", formatted: `${formatNumber(aVal)} m/s^2` },
          unitCheck: "SI consistent (N / kg = m/s^2)",
          steps,
        };
      }
      if (known.F && known.a && !known.m && Math.abs(known.a.value) > EPS) {
        const mVal = known.F.value / known.a.value;
        steps.push("Formula (Newton's 2nd Law): m = F / a");
        steps.push(`m = ${formatNumber(known.F.value)} N / ${formatNumber(known.a.value)} m/s^2 = ${formatNumber(mVal)} kg`);
        return {
          ok: true,
          formulaName: "Newton's Second Law of Motion",
          formula: "F = m * a",
          knowns: { F: known.F, a: known.a },
          unknown: { symbol: "m", name: "Mass", value: mVal, unit: "kg", formatted: `${formatNumber(mVal)} kg` },
          unitCheck: "SI consistent (N / (m/s^2) = kg)",
          steps,
        };
      }
    }

    // 8. Kinematics: s = u*t + 0.5*a*t^2 and v = u + a*t
    if (known.u && known.a && known.t) {
      if (/displacement|distance|\bs\b/i.test(lower) && !known.s) {
        const sVal = known.u.value * known.t.value + 0.5 * known.a.value * known.t.value * known.t.value;
        steps.push("Formula (2nd Equation of Motion): s = ut + 1/2 at^2");
        steps.push(`s = (${formatNumber(known.u.value)})(${formatNumber(known.t.value)}) + 0.5(${formatNumber(known.a.value)})(${formatNumber(known.t.value)})^2 = ${formatNumber(sVal)} m`);
        return {
          ok: true,
          formulaName: "Second Equation of Motion",
          formula: "s = u*t + 0.5*a*t^2",
          knowns: { u: known.u, a: known.a, t: known.t },
          unknown: { symbol: "s", name: "Displacement", value: sVal, unit: "m", formatted: `${formatNumber(sVal)} m` },
          unitCheck: "SI consistent ((m/s)*s + (m/s^2)*s^2 = m)",
          steps,
        };
      }
      const vVal = known.u.value + known.a.value * known.t.value;
      steps.push("Formula (1st Equation of Motion): v = u + at");
      steps.push(`v = ${formatNumber(known.u.value)} + (${formatNumber(known.a.value)})(${formatNumber(known.t.value)}) = ${formatNumber(vVal)} m/s`);
      return {
        ok: true,
        formulaName: "First Equation of Motion",
        formula: "v = u + a*t",
        knowns: { u: known.u, a: known.a, t: known.t },
        unknown: { symbol: "v", name: "Final Velocity", value: vVal, unit: "m/s", formatted: `${formatNumber(vVal)} m/s` },
        unitCheck: "SI consistent (m/s + (m/s^2)*s = m/s)",
        steps,
      };
    }

    if (known.u && known.v && known.t && !known.a && Math.abs(known.t.value) > EPS) {
      const aVal = (known.v.value - known.u.value) / known.t.value;
      steps.push("Formula (1st Equation of Motion): a = (v - u) / t");
      steps.push(`a = (${formatNumber(known.v.value)} - ${formatNumber(known.u.value)}) / ${formatNumber(known.t.value)} = ${formatNumber(aVal)} m/s^2`);
      return {
        ok: true,
        formulaName: "First Equation of Motion",
        formula: "v = u + a*t",
        knowns: { u: known.u, v: known.v, t: known.t },
        unknown: { symbol: "a", name: "Acceleration", value: aVal, unit: "m/s^2", formatted: `${formatNumber(aVal)} m/s^2` },
        unitCheck: "SI consistent ((m/s) / s = m/s^2)",
        steps,
      };
    }

    return { ok: false, error: "No solvable Grade 6–12 Physics formula with sufficient known quantities detected" };
  }

  // =========================================================================
  // 6. checkAccountancyBalance(text)
  // =========================================================================
  function parseMoney(str) {
    const cleaned = String(str || "").replace(/[₹$,\s]|Rs\.?/gi, "");
    const n = Number(cleaned);
    return Number.isFinite(n) ? n : null;
  }

  function checkAccountancyBalance(text) {
    const src = String(text || "");
    const steps = [];

    // Mode A: Debit / Credit Trial Balance or Journal entries
    // Number pattern supports Indian (1,00,000) & Western (50,000) commas without consuming trailing separator commas
    const NUM_PAT = "(\\d+(?:,\\d{2,3})*(?:\\.\\d+)?)";
    const drEntries = [];
    const crEntries = [];
    const drRe = new RegExp(`(?:^|[,;\\n])\\s*([^,;\\n]*?)\\b(?:dr\\.?|debit)\\b\\s*[:=]?\\s*(?:₹|Rs\\.?\\s*)?${NUM_PAT}`, "gi");
    const crRe = new RegExp(`(?:^|[,;\\n])\\s*([^,;\\n]*?)\\b(?:cr\\.?|credit)\\b\\s*[:=]?\\s*(?:₹|Rs\\.?\\s*)?${NUM_PAT}`, "gi");
    // Also match "₹5000 Dr" / "5000 Dr" style
    const postDrRe = new RegExp(`(?:₹|Rs\\.?\\s*)?${NUM_PAT}\\s*\\b(?:dr\\.?|debit)\\b`, "gi");
    const postCrRe = new RegExp(`(?:₹|Rs\\.?\\s*)?${NUM_PAT}\\s*\\b(?:cr\\.?|credit)\\b`, "gi");

    let m;
    while ((m = drRe.exec(src)) !== null) {
      const val = parseMoney(m[2]);
      if (val != null) drEntries.push({ label: (m[1] || "Debit").trim(), amount: val });
    }
    while ((m = crRe.exec(src)) !== null) {
      const val = parseMoney(m[2]);
      if (val != null) crEntries.push({ label: (m[1] || "Credit").trim(), amount: val });
    }
    if (drEntries.length === 0 && crEntries.length === 0) {
      while ((m = postDrRe.exec(src)) !== null) {
        const val = parseMoney(m[1]);
        if (val != null) drEntries.push({ label: "Dr", amount: val });
      }
      while ((m = postCrRe.exec(src)) !== null) {
        const val = parseMoney(m[1]);
        if (val != null) crEntries.push({ label: "Cr", amount: val });
      }
    }

    if (drEntries.length > 0 || crEntries.length > 0) {
      const totalDr = cleanZero(drEntries.reduce((s, e) => s + e.amount, 0));
      const totalCr = cleanZero(crEntries.reduce((s, e) => s + e.amount, 0));
      const difference = cleanZero(totalDr - totalCr);
      const balanced = Math.abs(difference) < 1e-6;
      steps.push(`Total Debit (Dr) = ${drEntries.map((e) => formatNumber(e.amount)).join(" + ")} = ₹${formatNumber(totalDr)}`);
      steps.push(`Total Credit (Cr) = ${crEntries.map((e) => formatNumber(e.amount)).join(" + ")} = ₹${formatNumber(totalCr)}`);
      steps.push(balanced ? "Trial Balance / Journal is BALANCED (Total Dr = Total Cr)." : `Unbalanced by ₹${formatNumber(Math.abs(difference))} (${difference > 0 ? "Debit excess" : "Credit excess"}).`);
      return {
        ok: true,
        mode: "debit_credit",
        balanced,
        totals: { totalDr, totalCr, difference },
        drEntries,
        crEntries,
        summary: balanced
          ? `Balanced: Total Dr (₹${formatNumber(totalDr)}) = Total Cr (₹${formatNumber(totalCr)})`
          : `Unbalanced: Total Dr (₹${formatNumber(totalDr)}) ≠ Total Cr (₹${formatNumber(totalCr)}), diff ₹${formatNumber(Math.abs(difference))}`,
        steps,
      };
    }

    // Mode B: Class 12 Financial Ratios
    const extractVal = (re) => {
      const match = src.match(re);
      return match ? parseMoney(match[1]) : null;
    };

    const currentAssets = extractVal(/current\s+assets?\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const currentLiab = extractVal(/current\s+liabilit(?:y|ies)\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const debt = extractVal(/(?:long[- ]?term\s+debt|total\s+debt|debt)\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const equity = extractVal(/(?:shareholders['’]?\s+funds?|equity)\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const grossProfit = extractVal(/gross\s+profit\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const netSales = extractVal(/(?:net\s+sales|revenue\s+from\s+operations|sales)\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);

    const ratios = {};
    if (currentAssets != null && currentLiab != null && currentLiab > 0) {
      const cr = currentAssets / currentLiab;
      ratios.currentRatio = { value: Number(cr.toFixed(2)), formatted: `${formatNumber(cr, 2)} : 1` };
      steps.push(`Current Ratio = Current Assets / Current Liabilities = ${formatNumber(currentAssets)} / ${formatNumber(currentLiab)} = ${ratios.currentRatio.formatted}`);
    }
    if (debt != null && equity != null && equity > 0) {
      const der = debt / equity;
      ratios.debtEquityRatio = { value: Number(der.toFixed(2)), formatted: `${formatNumber(der, 2)} : 1` };
      steps.push(`Debt-Equity Ratio = Debt / Equity = ${formatNumber(debt)} / ${formatNumber(equity)} = ${ratios.debtEquityRatio.formatted}`);
    }
    if (grossProfit != null && netSales != null && netSales > 0) {
      const gpPct = (grossProfit / netSales) * 100;
      ratios.grossProfitPercent = { value: Number(gpPct.toFixed(2)), formatted: `${formatNumber(gpPct, 2)}%` };
      steps.push(`Gross Profit Ratio = (Gross Profit / Net Sales) × 100 = (${formatNumber(grossProfit)} / ${formatNumber(netSales)}) × 100 = ${ratios.grossProfitPercent.formatted}`);
    }
    if (Object.keys(ratios).length > 0) {
      const summary = Object.entries(ratios).map(([k, v]) => `${k}: ${v.formatted}`).join("; ");
      return { ok: true, mode: "ratios", ratios, summary, steps };
    }

    // Mode C: Accounting Equation (Assets = Liabilities + Capital)
    const assets = extractVal(/\bassets?\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const liabilities = extractVal(/\bliabilit(?:y|ies)\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
    const capital = extractVal(/\b(?:capital|owner['’]?s?\s+equity)\s*(?:=|of|is|:)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);

    const presentCount = [assets, liabilities, capital].filter((x) => x != null).length;
    if (presentCount >= 2) {
      if (presentCount === 3) {
        const rhs = liabilities + capital;
        const balanced = Math.abs(assets - rhs) < 1e-6;
        steps.push(`Accounting Equation: Assets = Liabilities + Capital`);
        steps.push(`LHS (Assets) = ₹${formatNumber(assets)}, RHS (Liabilities + Capital) = ₹${formatNumber(liabilities)} + ₹${formatNumber(capital)} = ₹${formatNumber(rhs)}`);
        steps.push(balanced ? "Equation is BALANCED." : `Equation is UNBALANCED by ₹${formatNumber(Math.abs(assets - rhs))}.`);
        return {
          ok: true,
          mode: "accounting_equation",
          balanced,
          totals: { assets, liabilities, capital, difference: cleanZero(assets - rhs) },
          summary: balanced
            ? `Accounting Equation Balanced: ₹${formatNumber(assets)} = ₹${formatNumber(liabilities)} + ₹${formatNumber(capital)}`
            : `Accounting Equation Unbalanced: ₹${formatNumber(assets)} ≠ ₹${formatNumber(rhs)}`,
          steps,
        };
      }
      if (assets == null) {
        const calc = liabilities + capital;
        steps.push(`Assets = Liabilities + Capital = ₹${formatNumber(liabilities)} + ₹${formatNumber(capital)} = ₹${formatNumber(calc)}`);
        return { ok: true, mode: "accounting_equation", balanced: true, missing: { field: "Assets", value: calc }, summary: `Assets = ₹${formatNumber(calc)}`, steps };
      }
      if (liabilities == null) {
        const calc = assets - capital;
        steps.push(`Liabilities = Assets - Capital = ₹${formatNumber(assets)} - ₹${formatNumber(capital)} = ₹${formatNumber(calc)}`);
        return { ok: true, mode: "accounting_equation", balanced: true, missing: { field: "Liabilities", value: calc }, summary: `Liabilities = ₹${formatNumber(calc)}`, steps };
      }
      if (capital == null) {
        const calc = assets - liabilities;
        steps.push(`Capital = Assets - Liabilities = ₹${formatNumber(assets)} - ₹${formatNumber(liabilities)} = ₹${formatNumber(calc)}`);
        return { ok: true, mode: "accounting_equation", balanced: true, missing: { field: "Capital", value: calc }, summary: `Capital = ₹${formatNumber(calc)}`, steps };
      }
    }

    return { ok: false, error: "No Accountancy Dr/Cr list, Accounting Equation, or Class 12 ratio inputs detected" };
  }

  // =========================================================================
  // 7. checkEconomicsCalc(text)
  // =========================================================================
  function checkEconomicsCalc(text) {
    const src = String(text || "");
    const steps = [];

    // Mode 1: Price Elasticity of Demand (Ed = %ΔQ / %ΔP)
    if (/elasticity|\bed\b|quantity\s+demanded|price\s+(?:rises|falls|increases|decreases|changes)/i.test(src)) {
      // Sub-mode 1A: Direct percentages
      const qPctMatch = src.match(/(?:quantity(?:\s+demanded)?|demand|ΔQ|dQ)\s*(?:changes?|rises?|increases?|falls?|decreases?|drops?|=)?\s*(?:by\s+)?([-+]?\d+(?:\.\d+)?)\s*%/i);
      const pPctMatch = src.match(/(?:price|ΔP|dP)\s*(?:changes?|rises?|increases?|falls?|decreases?|drops?|=)?\s*(?:by\s+)?([-+]?\d+(?:\.\d+)?)\s*%/i);
      if (qPctMatch && pPctMatch) {
        let pctQ = Number(qPctMatch[1]);
        let pctP = Number(pPctMatch[1]);
        if (/falls?|decreases?|drops?/i.test(qPctMatch[0]) && pctQ > 0) pctQ = -pctQ;
        if (/falls?|decreases?|drops?/i.test(pPctMatch[0]) && pctP > 0) pctP = -pctP;
        if (Math.abs(pctP) > EPS) {
          const ed = pctQ / pctP;
          const absEd = Math.abs(ed);
          const classification = absEd > 1 + EPS ? "Elastic (|Ed| > 1)" : Math.abs(absEd - 1) <= EPS ? "Unitary Elastic (|Ed| = 1)" : absEd > EPS ? "Inelastic (|Ed| < 1)" : "Perfectly Inelastic (Ed = 0)";
          steps.push("Formula: Ed = (%ΔQ) / (%ΔP)");
          steps.push(`Ed = (${formatNumber(pctQ)}%) / (${formatNumber(pctP)}%) = ${formatNumber(ed, 3)} (|Ed| = ${formatNumber(absEd, 3)})`);
          steps.push(`Classification: ${classification}`);
          return {
            ok: true,
            mode: "price_elasticity",
            result: Number(ed.toFixed(4)),
            absResult: Number(absEd.toFixed(4)),
            classification,
            summary: `Price Elasticity of Demand Ed = ${formatNumber(ed, 3)} (|Ed| = ${formatNumber(absEd, 3)} — ${classification})`,
            steps,
          };
        }
      }

      // Sub-mode 1B: P1, P2, Q1, Q2 explicit or "price from P1 to P2 ... quantity from Q1 to Q2"
      const p1m = src.match(/\bP1\s*=\s*([-+]?\d+(?:\.\d+)?)/i);
      const p2m = src.match(/\bP2\s*=\s*([-+]?\d+(?:\.\d+)?)/i);
      const q1m = src.match(/\bQ1\s*=\s*([-+]?\d+(?:\.\d+)?)/i);
      const q2m = src.match(/\bQ2\s*=\s*([-+]?\d+(?:\.\d+)?)/i);
      const pRange = src.match(/price[^0-9]*?(?:from\s+)?(?:₹|Rs\.?\s*)?(\d+(?:\.\d+)?)\s*(?:to|->|→)\s*(?:₹|Rs\.?\s*)?(\d+(?:\.\d+)?)/i);
      const qRange = src.match(/(?:quantity|demand)[^0-9]*?(?:from\s+)?(\d+(?:\.\d+)?)\s*(?:units?\s*)?(?:to|->|→)\s*(\d+(?:\.\d+)?)/i);

      const P1 = p1m ? Number(p1m[1]) : pRange ? Number(pRange[1]) : null;
      const P2 = p2m ? Number(p2m[1]) : pRange ? Number(pRange[2]) : null;
      const Q1 = q1m ? Number(q1m[1]) : qRange ? Number(qRange[1]) : null;
      const Q2 = q2m ? Number(q2m[1]) : qRange ? Number(qRange[2]) : null;

      if (P1 != null && P2 != null && Q1 != null && Q2 != null && Math.abs(P1) > EPS && Math.abs(Q1) > EPS && Math.abs(P2 - P1) > EPS) {
        const pctP = ((P2 - P1) / P1) * 100;
        const pctQ = ((Q2 - Q1) / Q1) * 100;
        const ed = pctQ / pctP;
        const absEd = Math.abs(ed);
        const classification = absEd > 1 + EPS ? "Elastic (|Ed| > 1)" : Math.abs(absEd - 1) <= EPS ? "Unitary Elastic (|Ed| = 1)" : absEd > EPS ? "Inelastic (|Ed| < 1)" : "Perfectly Inelastic (Ed = 0)";
        steps.push(`%ΔQ = ((${formatNumber(Q2)} - ${formatNumber(Q1)}) / ${formatNumber(Q1)}) × 100 = ${formatNumber(pctQ, 2)}%`);
        steps.push(`%ΔP = ((${formatNumber(P2)} - ${formatNumber(P1)}) / ${formatNumber(P1)}) × 100 = ${formatNumber(pctP, 2)}%`);
        steps.push(`Ed = %ΔQ / %ΔP = ${formatNumber(ed, 3)} (|Ed| = ${formatNumber(absEd, 3)}) — ${classification}`);
        return {
          ok: true,
          mode: "price_elasticity",
          result: Number(ed.toFixed(4)),
          absResult: Number(absEd.toFixed(4)),
          classification,
          summary: `Price Elasticity of Demand Ed = ${formatNumber(ed, 3)} (|Ed| = ${formatNumber(absEd, 3)} — ${classification})`,
          steps,
        };
      }
    }

    // Mode 2: Investment Multiplier (k = 1 / (1 - MPC) or 1 / MPS)
    const mpcMatch = src.match(/\bMPC\s*(?:=|is|of)?\s*(0?\.\d+|\d+(?:\.\d+)?)\b/i);
    const mpsMatch = src.match(/\bMPS\s*(?:=|is|of)?\s*(0?\.\d+|\d+(?:\.\d+)?)\b/i);
    if (mpcMatch || mpsMatch) {
      const mpc = mpcMatch ? Number(mpcMatch[1]) : 1 - Number(mpsMatch[1]);
      const mps = mpsMatch ? Number(mpsMatch[1]) : 1 - mpc;
      if (mps > 0 && mps <= 1) {
        const k = 1 / mps;
        steps.push(`Given: MPC = ${formatNumber(mpc, 3)}, MPS = 1 - MPC = ${formatNumber(mps, 3)}`);
        steps.push(`Investment Multiplier k = 1 / (1 - MPC) = 1 / ${formatNumber(mps, 3)} = ${formatNumber(k, 3)}`);
        const dIMatch = src.match(/(?:ΔI|dI|change\s+in\s+investment|investment\s+increases?\s+by)\s*(?:=|of|is)?\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/i);
        let deltaY = null;
        if (dIMatch) {
          const dI = parseMoney(dIMatch[1]);
          deltaY = k * dI;
          steps.push(`Change in Income ΔY = k × ΔI = ${formatNumber(k, 3)} × ${formatNumber(dI)} = ${formatNumber(deltaY, 2)}`);
        }
        return {
          ok: true,
          mode: "multiplier",
          result: Number(k.toFixed(4)),
          mpc,
          mps,
          deltaY,
          summary: deltaY != null ? `Multiplier k = ${formatNumber(k, 3)}, ΔY = ${formatNumber(deltaY, 2)}` : `Investment Multiplier k = ${formatNumber(k, 3)} (MPC = ${formatNumber(mpc, 3)}, MPS = ${formatNumber(mps, 3)})`,
          steps,
        };
      }
    }

    // Mode 3: GDP Expenditure Identity Y = C + I + G + (X - M)
    const cM = src.match(/\bC\s*=\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/);
    const iM = src.match(/\bI\s*=\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/);
    const gM = src.match(/\bG\s*=\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/);
    const xM = src.match(/\bX\s*=\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/);
    const mM = src.match(/\bM\s*=\s*(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)/);
    if (cM && iM && gM) {
      const C = parseMoney(cM[1]);
      const I = parseMoney(iM[1]);
      const G = parseMoney(gM[1]);
      const X = xM ? parseMoney(xM[1]) : 0;
      const M = mM ? parseMoney(mM[1]) : 0;
      const nx = X - M;
      const Y = C + I + G + nx;
      steps.push("Formula (GDP Expenditure Identity): Y = C + I + G + (X - M)");
      steps.push(`Net Exports (X - M) = ${formatNumber(X)} - ${formatNumber(M)} = ${formatNumber(nx)}`);
      steps.push(`Y = ${formatNumber(C)} + ${formatNumber(I)} + ${formatNumber(G)} + (${formatNumber(nx)}) = ${formatNumber(Y)}`);
      return {
        ok: true,
        mode: "gdp_identity",
        result: Y,
        components: { C, I, G, X, M, netExports: nx },
        summary: `GDP (Y) = ${formatNumber(Y)}`,
        steps,
      };
    }

    // Mode 4: Percentage change from A to B
    const pctChangeMatch = src.match(/percentage\s+change\s+from\s+([-+]?\d+(?:\.\d+)?)\s+to\s+([-+]?\d+(?:\.\d+)?)/i);
    if (pctChangeMatch) {
      const a = Number(pctChangeMatch[1]);
      const b = Number(pctChangeMatch[2]);
      if (Math.abs(a) > EPS) {
        const pct = ((b - a) / a) * 100;
        steps.push(`% Change = ((${formatNumber(b)} - ${formatNumber(a)}) / ${formatNumber(a)}) × 100 = ${formatNumber(pct, 2)}%`);
        return {
          ok: true,
          mode: "percentage_change",
          result: Number(pct.toFixed(4)),
          summary: `Percentage change = ${pct >= 0 ? "+" : ""}${formatNumber(pct, 2)}%`,
          steps,
        };
      }
    }

    return { ok: false, error: "No supported Economics calculation (Ed, GDP, Multiplier, % change) detected" };
  }

  // =========================================================================
  // 8. runVerificationSuite(question, allowedTools)
  // =========================================================================
  function normalizeAllowedTools(allowedTools) {
    if (!Array.isArray(allowedTools) || allowedTools.length === 0) {
      return new Set(["math_solver", "chem_balancer", "molar_mass", "unit_checker", "ledger_checker", "econ_calc"]);
    }
    const set = new Set();
    for (const t of allowedTools) {
      const k = String(t || "").toLowerCase().trim();
      if (!k) continue;
      set.add(k);
      if (k.includes("math") || k.includes("algebra") || k.includes("calc")) set.add("math_solver");
      if (k.includes("chem") || k.includes("stoich") || k.includes("molar")) {
        set.add("chem_balancer");
        set.add("molar_mass");
      }
      if (k.includes("phys") || k.includes("unit")) set.add("unit_checker");
      if (k.includes("ledger") || k.includes("account") || k.includes("ratio")) set.add("ledger_checker");
      if (k.includes("econ") || k.includes("gdp") || k.includes("elastic")) set.add("econ_calc");
    }
    return set;
  }

  function extractArithmeticSubexpression(question) {
    const norm = normalizeMathText(question);
    if (/->|-->|=>|→|=/.test(norm)) return null;
    // Direct expression check
    if (/^[0-9a-zA-Z\s.+\-*/^%()]+$/.test(norm) && /[+\-*/^%]|\b(?:sqrt|sin|cos|tan|log|ln|abs)\b/i.test(norm)) {
      return norm;
    }
    // Extract after keywords like "calculate", "evaluate", "compute", "what is", "value of"
    const m = norm.match(/(?:calculate|evaluate|compute|simplify|find\s+the\s+value\s+of|what\s+is)\s+([0-9.+\-*/^%()\s]+(?:(?:sqrt|sin|cos|tan|sind|cosd|tand|log|ln|abs|pi|e|deg)[0-9.+\-*/^%()\s]*)*)/i);
    if (m) {
      const cand = m[1].replace(/[?.!,;:]+$/, "").trim();
      if (/[0-9]/.test(cand) && /[+\-*/^%]|\b(?:sqrt|sin|cos|tan|log|ln|abs)\b/i.test(cand)) {
        return cand;
      }
    }
    return null;
  }

  function runVerificationSuite(question, allowedTools) {
    const q = String(question || "").trim();
    const tools = normalizeAllowedTools(allowedTools);
    const toolsUsed = [];
    const verifiedFacts = [];

    if (!q) {
      return { ran: false, toolsUsed: [], verifiedFacts: [], promptScratchpad: "" };
    }

    // 1. Chemical Equation Balancer
    if (tools.has("chem_balancer") && /(?:-->|->|=>|→|⟶|⇌)/.test(q)) {
      const res = balanceChemicalEquation(q);
      if (res.ok) {
        toolsUsed.push("chem_balancer");
        verifiedFacts.push({
          tool: "chem_balancer",
          summary: `Balanced chemical equation: ${res.balanced}`,
          steps: res.steps,
          result: res,
        });
      }
    }

    // 2. Molar Mass Calculator
    if (tools.has("molar_mass") && /(?:molar\s+mass|molecular\s+mass|molecular\s+weight|formula\s+mass)/i.test(q)) {
      const res = computeMolarMass(q);
      if (res.ok) {
        toolsUsed.push("molar_mass");
        verifiedFacts.push({
          tool: "molar_mass",
          summary: `Molar mass of ${res.formula} = ${res.roundedMolarMass} g/mol`,
          steps: res.steps,
          result: res,
        });
      }
    }

    // 3. Physics Formula & SI Unit Checker
    if (tools.has("unit_checker")) {
      const res = checkPhysicsFormula(q);
      if (res.ok) {
        toolsUsed.push("unit_checker");
        verifiedFacts.push({
          tool: "unit_checker",
          summary: `${res.formulaName} (${res.formula}): ${res.unknown.symbol} = ${res.unknown.formatted} [${res.unitCheck}]`,
          steps: res.steps,
          result: res,
        });
      }
    }

    // 4. Accountancy Checker
    if (tools.has("ledger_checker")) {
      const res = checkAccountancyBalance(q);
      if (res.ok) {
        toolsUsed.push("ledger_checker");
        verifiedFacts.push({
          tool: "ledger_checker",
          summary: res.summary,
          steps: res.steps,
          result: res,
        });
      }
    }

    // 5. Economics Calculator
    if (tools.has("econ_calc")) {
      const res = checkEconomicsCalc(q);
      if (res.ok) {
        toolsUsed.push("econ_calc");
        verifiedFacts.push({
          tool: "econ_calc",
          summary: res.summary,
          steps: res.steps,
          result: res,
        });
      }
    }

    // 6. Math Solver (Linear/Quadratic + Safe Arithmetic) — skip if physics/econ already claimed an '=' equation
    if (tools.has("math_solver")) {
      if (q.includes("=") && !toolsUsed.includes("unit_checker") && !toolsUsed.includes("econ_calc") && !toolsUsed.includes("ledger_checker")) {
        const eqRes = solveLinearOrQuadratic(q);
        if (eqRes.ok) {
          toolsUsed.push("math_solver");
          verifiedFacts.push({
            tool: "math_solver",
            summary: `${eqRes.type === "quadratic" ? "Quadratic" : "Linear"} solution (${eqRes.standardForm}): ${eqRes.formattedRoots}`,
            steps: eqRes.steps,
            result: eqRes,
          });
        }
      } else {
        const arithExpr = extractArithmeticSubexpression(q);
        if (arithExpr) {
          const arRes = evaluateArithmetic(arithExpr);
          if (arRes.ok) {
            toolsUsed.push("math_solver");
            verifiedFacts.push({
              tool: "math_solver",
              summary: `${arRes.normalized} = ${arRes.formatted}`,
              steps: arRes.steps,
              result: arRes,
            });
          }
        }
      }
    }

    let promptScratchpad = "";
    if (verifiedFacts.length > 0) {
      const blocks = verifiedFacts.map((f, idx) => {
        const stepLines = (f.steps || []).map((s) => `  - ${s}`).join("\n");
        return `[Fact ${idx + 1} · ${f.tool}] ${f.summary}\n${stepLines}`;
      });
      promptScratchpad = `[VERIFIED_TOOL_SCRATCHPAD]\n${blocks.join("\n")}\n[/VERIFIED_TOOL_SCRATCHPAD]`;
    }

    return {
      ran: verifiedFacts.length > 0,
      toolsUsed,
      verifiedFacts,
      promptScratchpad,
    };
  }

  return {
    version: "1.0.0",
    ATOMIC_WEIGHTS,
    evaluateArithmetic,
    solveLinearOrQuadratic,
    parseChemicalFormula,
    balanceChemicalEquation,
    computeMolarMass,
    checkPhysicsFormula,
    checkAccountancyBalance,
    checkEconomicsCalc,
    runVerificationSuite,
  };
});
